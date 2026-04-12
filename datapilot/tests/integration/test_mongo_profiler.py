from foundation.connectors.connector_factory import ConnectorFactory
from foundation.semantic_layer.auto_profiler import AutoProfiler

uri = "mongodb+srv://sarfarazhussainwork_db_user:5XFlGDjJ2076FDKj@cluster0.snoicab.mongodb.net/Natwest"
try:
    factory = ConnectorFactory.get_instance()
    connector = factory.create_from_database(uri)
    print("Connector instantiated")
    
    tables = connector.get_tables()
    print(f"Tables found: {tables}")
    
    if tables:
        table_name = tables[0]
        profiler = AutoProfiler()
        profile = profiler.profile(connector, table_name)
        print("Profile generated!")
        print(f"Columns: {len(profile.columns)}")
    else:
        print("No tables available!")
except Exception as e:
    import traceback
    traceback.print_exc()
