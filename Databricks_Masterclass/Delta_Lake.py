# Databricks notebook source
# Errors: 
#     No external location. salesdb is a Unity Catalog schema. A table there can use LOCATION 'abfss://...' only if that path is under a registered external location. None covered dldatabricksmasterclass, so you got NO_PARENT_EXTERNAL_LOCATION_FOR_PATH. Your spark.conf.set keys in Initial_Setup don't count. They're why the DataFrame write in Cell 2 worked, but Unity Catalog ignores them when it creates a table.

# Missing Azure role. Unity Catalog reaches storage through the Access Connector's managed identity, not your service principal. That identity had no role on the storage account, so creating the external location failed with a 403 until you assigned Storage Blob Data Contributor.

# Wrong credential. The only credential available, databricks_masterclass, is the workspace's default credential. Unity Catalog only lets it reach the workspace's own managed storage. I created a separate credential, dl_masterclass_cred, on the same Access Connector.

# COMMAND ----------

# MAGIC %run "Databricks_Masterclass/Initial_Setup"

# COMMAND ----------

sales_df.write.format("delta")\
    .mode("overwrite")\
    .option("path",f"abfss://destination@{suffix}/sales")\
    .save()

# COMMAND ----------

# MAGIC %md
# MAGIC ### Managed vs External Table

# COMMAND ----------

# MAGIC %sql
# MAGIC create table if not exists salesdb.managed_table
# MAGIC (
# MAGIC     id int,
# MAGIC     name string,
# MAGIC     marks int
# MAGIC )
# MAGIC -- USING DELTA (default, even if we do not mention explicitly, it will automatically create a delta table)

# COMMAND ----------

# MAGIC %sql
# MAGIC -- insert into salesdb.external_table
# MAGIC -- values (1, 'John', 90),
# MAGIC --        (2, 'Mary', 80),
# MAGIC --        (3, 'Mike', 70);
# MAGIC -- select * from salesdb.managed_table;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- External Table
# MAGIC create table if not exists salesdb.external_table
# MAGIC (
# MAGIC     id int,
# MAGIC     name string,
# MAGIC     marks int
# MAGIC )
# MAGIC USING DELTA
# MAGIC LOCATION 'abfss://destination@dldatabricksmasterclass.dfs.core.windows.net/salesdb/external_table'

# COMMAND ----------

# MAGIC %sql
# MAGIC -- select * from salesdb.external_table;
# MAGIC describe history salesdb.external_table;

# COMMAND ----------

# MAGIC %sql
# MAGIC insert into salesdb.external_table
# MAGIC values (6, 'Johnyy', 90),
# MAGIC        (8, 'Maryyy', 80);

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from salesdb.external_table ;

# COMMAND ----------

# MAGIC %sql
# MAGIC restore table salesdb.external_table to version as of 2; 

# COMMAND ----------

# MAGIC %md 
# MAGIC ### VACUUM Command [Physically deletes the files from the cloud storage.]

# COMMAND ----------

# VACUUM  salesdb.external_table;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Optimization & Zorder_By

# COMMAND ----------

# MAGIC %sql
# MAGIC OPTIMIZE salesdb.external_table ZORDER BY (id);

# COMMAND ----------

# MAGIC %md
# MAGIC ### AutoLoader

# COMMAND ----------

df =  spark.readStream.format("cloudfiles")\
    .option("cloudFiles.format", "parquet")\
    .option("cloudFiles.schemaLocation", "abfss://al-destination@dldatabricksmasterclass.dfs.core.windows.net/checkpoint")\
    .load("abfss://al-source@dldatabricksmasterclass.dfs.core.windows.net")


# COMMAND ----------

df.writeStream.format("delta")\
    .option("checkpointLocation", "abfss://al-destination@dldatabricksmasterclass.dfs.core.windows.net/checkpoint")\
    .trigger(processingTime = "5 seconds")\
    .start("abfss://al-destination@dldatabricksmasterclass.dfs.core.windows.net/data")
