# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "b73f2fa1-d04c-493c-942b-16f428451030",
# META       "default_lakehouse_name": "ACA_LH_BRONZE",
# META       "default_lakehouse_workspace_id": "6a214ec1-6251-49ca-b372-202f54fa0979",
# META       "known_lakehouses": [
# META         {
# META           "id": "b73f2fa1-d04c-493c-942b-16f428451030"
# META         }
# META       ]
# META     }
# META   }
# META }

# CELL ********************

orders = (
    spark.read
    .option("header", True)
    .schema("order_id STRING, quantity INT")
    .csv("Files/orders.csv")
)

display(orders)
orders.printSchema()

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

orders.write.format("delta").mode("errorifexists").saveAsTable("orders")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
