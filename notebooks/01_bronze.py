from pyspark.sql.functions import *

# --------------------------------------------------
# Bronze Layer - Community Members
# --------------------------------------------------

community_members_df = (
    spark.read
         .option("header", "true")
         .option("inferSchema", "true")
         .csv("/Volumes/workspace/default/northgate_raw/community_members.csv")
         .withColumn(
              "source_file_name",
              col("_metadata.file_path")
          )
         .withColumn(
              "load_time",
              current_timestamp()
          )
)

community_members_df.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable("bronze_community_members")

print("bronze_community_members created")


# --------------------------------------------------
# Bronze Layer - Sites
# --------------------------------------------------

sites_df = (
    spark.read
         .option("header", "true")
         .option("inferSchema", "true")
         .csv("/Volumes/workspace/default/northgate_raw/sites.csv")
         .withColumn(
              "source_file_name",
              col("_metadata.file_path")
          )
         .withColumn(
              "load_time",
              current_timestamp()
          )
)

sites_df.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable("bronze_sites")

print("bronze_sites created")


# --------------------------------------------------
# Bronze Layer - Visits
# --------------------------------------------------

visits_df = (
    spark.read
         .option("header", "true")
         .option("inferSchema", "true")
         .csv("/Volumes/workspace/default/northgate_raw/visits.csv")
         .withColumn(
              "source_file_name",
              col("_metadata.file_path")
          )
         .withColumn(
              "load_time",
              current_timestamp()
          )
)

visits_df.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable("bronze_visits")

print("bronze_visits created")