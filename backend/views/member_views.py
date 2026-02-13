from rest_framework.decorators import api_view
from rest_framework.response import Response
from backend.utils import get_user_profiles_collection

@api_view(['GET'])
def profile_list(request):
    collection = get_user_profiles_collection()
    # Fetch user profiles with relevant fields
    cursor = collection.find({}, {
        '_id': 0, 
        'employeeId': 1, 
        'employeeName': 1, 
        'email': 1, 
        'primaryRole': 1, 
        'additionalRoles': 1,
        'profileImage': 1
    })
    
    profiles = []
    for doc in cursor:
        # Determine Role
        role = 'Employee' # Default
        
        primary = doc.get('primaryRole', '')
        additional = doc.get('additionalRoles', [])
        
        roles_set = set()
        if primary:
            roles_set.add(primary)
        if additional:
            for r in additional:
                roles_set.add(r)
        
        # Mapping Logic
        # ST-R-A -> Admin (Assuming High Level)
        # ST-R-HOD -> HOD
        # ST-R-EMP -> Employee
        
        if 'ST-R-A' in roles_set:
            role = 'Admin'
        elif 'ST-R-HOD' in roles_set:
            role = 'HOD'
        elif 'ST-R-TL' in roles_set: # Anticipating TL role code
             role = 'TL'
        
        # Map fields to frontend expected format
        profile = {
            'employeeId': doc.get('employeeId'),
            'name': doc.get('employeeName'),
            'email': doc.get('email'),
            'role': role,
            'raw_roles': list(roles_set),
            'profileImage': doc.get('profileImage')
        }
        profiles.append(profile)
        
    return Response(profiles)
