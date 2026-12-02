from fastapi import FastAPI, HTTPException
from fastapi.encoders import jsonable_encoder
from databricks import sql
from dotenv import load_dotenv
from datetime import datetime
import os

# Load environment variables
load_dotenv()

HOSTNAME = os.getenv("DATABRICKS_SERVER_HOSTNAME")
HTTP_PATH = os.getenv("DATABRICKS_HTTP_PATH")
TOKEN = os.getenv("DATABRICKS_TOKEN")

print("HOSTNAME =", HOSTNAME)
print("HTTP_PATH =", HTTP_PATH)
print("TOKEN EXISTS =", bool(TOKEN))

app = FastAPI(
    title="Northgate Occupancy API"
)


def get_connection():
    return sql.connect(
        server_hostname=HOSTNAME,
        http_path=HTTP_PATH,
        access_token=TOKEN
    )


@app.get("/occupancy")
def get_occupancy(
    site_id: int,
    from_date: str,
    to_date: str
):

    try:

        start_date = datetime.strptime(
            from_date,
            "%Y-%m-%d"
        )

        end_date = datetime.strptime(
            to_date,
            "%Y-%m-%d"
        )

        if start_date > end_date:
            raise HTTPException(
                status_code=400,
                detail="Start date cannot be after end date"
            )

        query = f"""
            SELECT *
            FROM nightly_occupancy
            WHERE site_id = {site_id}
            AND occupancy_date BETWEEN
                '{from_date}'
                AND
                '{to_date}'
            ORDER BY occupancy_date
        """

        with get_connection() as conn:

            cursor = conn.cursor()

            cursor.execute(query)

            rows = cursor.fetchall()

            if len(rows) == 0:
                raise HTTPException(
                    status_code=404,
                    detail="No occupancy data found"
                )

            columns = [
                desc[0]
                for desc in cursor.description
            ]

            result = []

            for row in rows:

                record = dict(
                    zip(columns, row)
                )

                # Convert Databricks types
                if "occupancy_date" in record:
                    record["occupancy_date"] = str(
                        record["occupancy_date"]
                    )

                if "occupancy_rate" in record:
                    record["occupancy_rate"] = float(
                        record["occupancy_rate"]
                    )

                result.append(record)

            print("ROWS RETURNED:", len(result))

            if len(result) > 0:
                print("FIRST ROW:", result[0])

            return jsonable_encoder(result)

    except HTTPException:
        raise

    except Exception as e:

        print("ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )