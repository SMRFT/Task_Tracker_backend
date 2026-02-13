import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

def get_global_db_client():
    env_type = os.environ.get("ENV_CLASSIFICATION", "local")
    mongo_uri = os.environ.get("GLOBAL_DB_HOST")
    
    # In a real scenario, you might want to handle connection pooling or singletons
    if env_type == "test":
        client = MongoClient(mongo_uri)
    else:
        client = MongoClient(mongo_uri)
    
    return client

def get_user_profiles_collection():
    client = get_global_db_client()
    db_name = os.environ.get("GLOBAL_DB_NAME", "Global")
    db = client[db_name]
    return db['backend_diagnostics_profile']

def hydrate_members(data):
    """
    Helper to replace member IDs with full member objects (id, name, image).
    Accepts a single dict or a list of dicts.
    """
    if not data:
        return data
        
    is_list = isinstance(data, list)
    items = data if is_list else [data]
    
    # Collect all unique employee IDs across all items
    all_member_ids = set()
    for item in items:
        if not isinstance(item, dict):
             continue
             
        members = item.get('members', [])
        if members:
            for m in members:
                if isinstance(m, str):
                    all_member_ids.add(m)
                elif isinstance(m, dict) and 'employeeId' in m:
                    all_member_ids.add(m['employeeId'])

    if not all_member_ids:
        return data

    try:
        collection = get_user_profiles_collection()
        profiles_cursor = collection.find(
            {'employeeId': {'$in': list(all_member_ids)}},
            {'_id': 0, 'employeeId': 1, 'employeeName': 1, 'profileImage': 1}
        )
        
        profiles_map = {p['employeeId']: p for p in profiles_cursor}
    except Exception as e:
        print(f"Error fetching profiles: {e}")
        profiles_map = {}

    for item in items:
        if not isinstance(item, dict):
            continue
            
        # Hydrate Members
        raw_members = item.get('members', [])
        hydrated_members = []
        for m in raw_members:
            m_id = m if isinstance(m, str) else m.get('employeeId')
            if m_id in profiles_map:
                p = profiles_map[m_id]
                hydrated_members.append({
                    'employeeId': p['employeeId'],
                    'name': p.get('employeeName', 'Unknown'),
                    'profileImage': p.get('profileImage')
                })
            else:
                hydrated_members.append(m if isinstance(m, dict) else {'employeeId': m, 'name': 'Unknown'})
        item['members'] = hydrated_members
        
        # Hydrate Owner/Creator if exists (e.g. for Board)
        if 'employeeId' in item:
             e_id = item['employeeId']
             if e_id in profiles_map:
                 item['owner_details'] = profiles_map[e_id] # Add owner details without replacing ID for now
             elif e_id == 'SYSTEM':
                 item['owner_details'] = {'name': 'System', 'profileImage': None}

    return items if is_list else items[0]
