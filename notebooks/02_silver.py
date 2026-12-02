from pyspark.sql.functions import *
from pyspark.sql.types import *
from pyspark.sql import Row

# --------------------------------------------------
# Read Bronze Tables
# --------------------------------------------------

bronze_members = spark.table("bronze_community_members")

bronze_sites = spark.table("bronze_sites")

bronze_visits = spark.table("bronze_visits")


# --------------------------------------------------
# Silver Community Members
# --------------------------------------------------

silver_members = (
    bronze_members
    .dropDuplicates(["member_id"])
)

silver_members.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable("silver_community_members")

print("silver_community_members created")


# --------------------------------------------------
# Silver Sites
# --------------------------------------------------

silver_sites = (
    bronze_sites
    .dropDuplicates(["site_id"])
    .withColumn(
        "site_type",
        upper(col("site_type"))
    )
)

silver_sites.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable("silver_sites")

print("silver_sites created")


# --------------------------------------------------
# Convert Visit Data Types
# --------------------------------------------------

visits_typed = (
    bronze_visits
    .withColumn(
        "visit_id",
        col("visit_id").cast("int")
    )
    .withColumn(
        "member_id",
        col("member_id").cast("int")
    )
    .withColumn(
        "site_id",
        col("site_id").cast("int")
    )
    .withColumn(
        "bed_number",
        col("bed_number").cast("int")
    )
    .withColumn(
        "check_in",
        to_timestamp(col("check_in"))
    )
    .withColumn(
        "check_out",
        to_timestamp(col("check_out"))
    )
)


# --------------------------------------------------
# Data Quality Check 1
# Remove Duplicate Visits
# --------------------------------------------------

visits_dedup = (
    visits_typed
    .dropDuplicates(["visit_id"])
)


# --------------------------------------------------
# Data Quality Check 2
# Invalid Member References
# --------------------------------------------------

invalid_member_records = (
    visits_dedup.alias("v")
    .join(
        silver_members.alias("m"),
        col("v.member_id") == col("m.member_id"),
        "leftanti"
    )
)


# --------------------------------------------------
# Data Quality Check 3
# Invalid Dates
# --------------------------------------------------

invalid_date_records = (
    visits_dedup
    .filter(
        col("check_out") < col("check_in")
    )
)


# --------------------------------------------------
# Quarantine Records
# --------------------------------------------------

quarantine_records = (
    invalid_member_records
    .unionByName(
        invalid_date_records,
        allowMissingColumns=True
    )
)

quarantine_records.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable("quarantine_visits")

print("quarantine_visits created")


# --------------------------------------------------
# Valid Silver Visits
# --------------------------------------------------

silver_visits = (
    visits_dedup
    .filter(
        ~(col("check_out") < col("check_in"))
    )
)

silver_visits = (
    silver_visits.alias("v")
    .join(
        silver_members.alias("m"),
        col("v.member_id") == col("m.member_id"),
        "inner"
    )
    .select("v.*")
)

silver_visits.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable("silver_visits")

print("silver_visits created")


# --------------------------------------------------
# Data Quality Metrics Table
# --------------------------------------------------

dq_results = [
    Row(
        rule_name="Duplicate Visits",
        failed_records=
        visits_typed.count()
        - visits_dedup.count()
    ),
    Row(
        rule_name="Invalid Members",
        failed_records=
        invalid_member_records.count()
    ),
    Row(
        rule_name="Invalid Dates",
        failed_records=
        invalid_date_records.count()
    )
]

dq_df = spark.createDataFrame(dq_results)

dq_df.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable("data_quality_results")

print("data_quality_results created")