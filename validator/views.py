from django.shortcuts import render
from .services import validate_address, generate_random_address

def home(request):
    result = None
    address_input = ""
    
    if request.method == 'POST':
        # Check if random generation was requested
        if 'generate_random' in request.POST:
            # Determine type from button value or use 'all'
            address_type = request.POST.get('generate_random', 'all')
            # Generate random address
            random_result = generate_random_address(address_type)
            address_input = random_result['address']
            # Validate the generated address
            result = validate_address(address_input)
            # Add note that it was randomly generated
            if result.get('message'):
                result['message'] = f"[Randomly Generated] {result['message']}"
            else:
                result['message'] = "[Randomly Generated]"
        else:
            # Normal validation
            address_input = request.POST.get('address', '').strip()
            if address_input:
                result = validate_address(address_input)
            else:
                result = {
                    'input': '',
                    'type': 'Unknown',
                    'is_valid': False,
                    'status': 'Invalid',
                    'message': 'Please enter an address'
                }
    
    return render(request, 'validator/index.html', {
        'result': result,
        'address_input': address_input
    })