# Databricks notebook source
# Mounting
# Accessing the Data from DataLake
# Databricks ---- [service_principle (key)] ---- Azure Data Lake

# Steps:
# - Go to Entra ID
# - App Registrations
# - New Registration
# - xyz-serviceprinciple
# - Create and save client ID
# - Create a new client secret ()
# - Go to Sotrage Account IAM
# - Configure Storage Blob Data Contributor
# - Select user/service-principle -> Select Member (service-principle)




# COMMAND ----------

# Connection
storage_account = "dldatabricksmasterclass"
container = "source"

client_id = ""
tenant_id = ""
client_secret = ""

suffix = f"{storage_account}.dfs.core.windows.net"

spark.conf.set(f"fs.azure.account.auth.type.{suffix}", "OAuth")
spark.conf.set(f"fs.azure.account.oauth.provider.type.{suffix}",
               "org.apache.hadoop.fs.azurebfs.oauth2.ClientCredsTokenProvider")
spark.conf.set(f"fs.azure.account.oauth2.client.id.{suffix}", client_id)
spark.conf.set(f"fs.azure.account.oauth2.client.secret.{suffix}", client_secret)
spark.conf.set(f"fs.azure.account.oauth2.client.endpoint.{suffix}",
               f"https://login.microsoftonline.com/{tenant_id}/oauth2/token")

# COMMAND ----------

path = f"abfss://{container}@{suffix}/"
# display(dbutils.fs.ls(path))

# COMMAND ----------

# dbutils.widgets.text("p_user", "Aniket_Singh")

# COMMAND ----------

# dbutils.widgets.text("p_username", "Asing249")

# COMMAND ----------

# username = dbutils.widgets.get("p_username")
# print(username)

# COMMAND ----------

#https://adb-7405619105953317.17.azuredatabricks.net/?o=7405619105953317#secrets/createScope


# COMMAND ----------

dbutils.secrets.list(scope="masterclass-scope")

# COMMAND ----------

# dbutils.secrets.get(scope='masterclass-scope', key='username')

# COMMAND ----------

sales_df = spark.read.format("csv")\
    .option("header", True)\
    .option("inferSchema", True)\
    .load(f"{path}/Sales.csv")

# COMMAND ----------

from pyspark.sql.functions import *

# COMMAND ----------

# sales_df.withColumn("Item_Type", split(col("Item_Type"), ' ')).display()
# sales_df.withColumn("created_by", lit(username)).display()
sales_df.withColumn("Item_Visibility", col("Item_Visibility").cast(StringType())).display()