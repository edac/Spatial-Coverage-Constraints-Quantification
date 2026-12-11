# Convert the clear-pixel band of each selected UDM2 raster into a GeoJSON mask.
from osgeo import gdal, ogr, osr
import os
import json
import geopandas
import glob
from shapely.geometry import shape, MultiPolygon
import geopandas as gpd

sub_folders = [ f.path for f in os.scandir("/data/geodata/veg-mapping/Sevilleta/raw_data/" ) if f.is_dir() ]
sub_folders.sort()
for in_path in sub_folders:
 
    # Process folders whose paths contain 2021, excluding January 1 through 4.
    if '2021' in in_path:
        
        bad_paths = ['2021-01-04','2021-01-03','2021-01-02','2021-01-01']
        if any(sub in in_path for sub in bad_paths):
            print("Skipping " + in_path)
            continue

        print("Running:"+in_path)
       
        # Look one directory below each selected folder for files ending in udm2.tif.
        for in_path in glob.glob(os.path.join(in_path,"*","*udm2.tif")):
            print(in_path)
            out_path = in_path[:-4]+"_clear_mask_simple.geojson"

            # Each raster reuses the same intermediate GeoJSON path. Concurrent runs share it.
            temp_out_path = '/opt/veg-mapping/raster_to_vector_test.geojson'
            sourceRaster = gdal.Open(in_path)
            band = sourceRaster.GetRasterBand(1)
            bandArray = band.ReadAsArray()


            driver = ogr.GetDriverByName("GeoJSON")
            if os.path.exists(temp_out_path):
                driver.DeleteDataSource(temp_out_path)
            # The layer assumes input coordinates are WGS 84 / UTM zone 13N (EPSG:32613).
            srs = osr.SpatialReference()
            srs.ImportFromEPSG(32613)



            outDatasource = driver.CreateDataSource(temp_out_path)
            print("tempoutpath:")
            print(temp_out_path)
            print("srs:")
            print(srs)
            print('outdatasource:')
            print(outDatasource)
            outLayer = outDatasource.CreateLayer("polygonized", srs=srs)
            newField = ogr.FieldDefn('CLR', ogr.OFTInteger)
            outLayer.CreateField(newField)

            # Polygonize connected regions of equal pixel value. With no mask band,
            # all values are included, and field 0 (CLR) records each region's value.
            gdal.Polygonize(band, None, outLayer, 0, [], callback=None )


            # Close the vector dataset to flush its features before GeoPandas reads it.
            outDatasource.Destroy()
            sourceRaster = None
            gdf = geopandas.read_file(temp_out_path)
            gdf_wgs84 = gdf.to_crs("epsg:4326")    
            working_json=json.loads(gdf_wgs84.to_json())

            # Only CLR = 1 contributes to the output. Each raster needs at least one
            # clear region to initialize its own merged geometry.
            first=True
            for feat in working_json['features']:
                
                if feat["properties"]['CLR']==1:
                    
                    if first:
                        # Coordinates are now longitude and latitude, so the tolerance is in degrees.
                        merg_poly=shape(feat['geometry']).simplify(0.0001)
                        first=False

                        
                    else:
                        # Union the simplified clear regions into a single output geometry.
                        merg_poly = merg_poly.union(shape(feat['geometry']).simplify(0.0001))
            gs=gpd.GeoSeries(merg_poly)
            
            gs.to_json()
            # Write the single-feature GeoJSON beside its source raster.
            with open(out_path, 'w') as f:
                f.write(gs.to_json())
            print(1)