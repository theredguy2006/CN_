"""
Core validation service for IP and MAC addresses.
Implements RFC-compliant validation for IPv4, IPv6, and MAC addresses.
"""

import ipaddress
import re
import random
import string

def validate_address(input_string):
    """
    Main function to validate IP or MAC addresses.
    
    Args:
        input_string: The address to validate
        
    Returns:
        Dictionary with validation results
    """
    if not input_string or not input_string.strip():
        return {
            'input': input_string,
            'type': 'Unknown',
            'is_valid': False,
            'status': 'Invalid',
            'message': 'Please enter an address'
        }
    
    address = input_string.strip()
    
    # Try to validate as IP address first
    ip_result = validate_ip_address(address)
    if ip_result['type'] != 'Unknown':
        return ip_result
    
    # If not IP, try to validate as MAC address
    mac_result = validate_mac_address(address)
    return mac_result

def validate_ip_address(address):
    """
    Validate IP address (both IPv4 and IPv6).
    
    Returns:
        Dictionary with IP validation results
    """
    result = {
        'input': address,
        'type': 'Unknown',
        'is_valid': False,
        'status': 'Invalid',
        'message': '',
        'corrected': None
    }
    
    # First, check if it looks like IPv6 (contains :)
    if ':' in address:
        result['type'] = 'IPv6 Address'
        
        try:
            # Try to parse as IPv6
            ip_obj = ipaddress.IPv6Address(address)
            result['is_valid'] = True
            result['status'] = 'Valid'
            result['message'] = 'Valid IPv6 address'
            result['corrected'] = str(ip_obj)  # Normalized version
            
            # Additional IPv6 info
            if ip_obj.is_multicast:
                result['message'] += ' (Multicast)'
            elif ip_obj.is_link_local:
                result['message'] += ' (Link-local)'
            elif ip_obj.is_private:
                result['message'] += ' (Unique Local Address)'
            elif ip_obj.is_loopback:
                result['message'] += ' (Loopback)'
                
        except ValueError as e:
            error_msg = str(e)
            result['message'] = f'Invalid IPv6 address: {error_msg}'
            
            # Add detailed IPv6 error analysis
            detailed_msg = analyze_ipv6_error(address)
            if detailed_msg:
                result['message'] += f'. {detailed_msg}'
            
            # Try to suggest IPv6 correction
            try:
                # Remove any whitespace
                clean_addr = address.strip()
                # Try to add missing colons or fix format
                if ':::' in clean_addr:
                    # Replace multiple ::: with ::
                    fixed = clean_addr.replace(':::', '::')
                    ip_obj = ipaddress.IPv6Address(fixed)
                    result['corrected'] = str(ip_obj)
                    result['message'] += f'. Suggested: {result["corrected"]}'
            except:
                pass
    
    # Else, check if it looks like IPv4 (contains . but no :)
    elif '.' in address and ':' not in address:
        result['type'] = 'IPv4 Address'
        
        try:
            # Try to parse as IPv4
            ip_obj = ipaddress.IPv4Address(address)
            result['is_valid'] = True
            result['status'] = 'Valid'
            result['message'] = 'Valid IPv4 address'
            result['corrected'] = str(ip_obj)  # Normalized version
            
            # Additional IPv4 info
            if ip_obj.is_private:
                result['message'] += ' (Private IP - RFC 1918)'
            elif ip_obj.is_multicast:
                result['message'] += ' (Multicast address)'
            elif ip_obj.is_reserved:
                result['message'] += ' (Reserved address)'
            elif ip_obj.is_loopback:
                result['message'] += ' (Loopback)'
                
        except ValueError as e:
            # IPv4 parsing failed
            result['message'] = analyze_ipv4_error(address)
            result['corrected'] = suggest_ip_correction(address)
    
    else:
        # Doesn't look like IP at all
        result['type'] = 'Unknown'
        result['message'] = 'Address does not appear to be an IP address'
    
    return result

def analyze_ipv4_error(address):
    """Analyze IPv4 errors and return helpful message."""
    parts = address.split('.')
    messages = []
    
    if len(parts) != 4:
        messages.append(f'IPv4 requires exactly 4 octets, found {len(parts)}')
    
    for i, part in enumerate(parts, 1):
        if not part:
            messages.append(f'Octet {i} is empty')
            continue
        
        if not part.isdigit():
            messages.append(f'Octet {i} ("{part}") contains non-numeric characters')
        else:
            num = int(part)
            if num < 0 or num > 255:
                messages.append(f'Octet {i} value {num} is out of range (0-255)')
    
    if not messages:
        messages.append('Invalid IPv4 address format')
    
    return '; '.join(messages)

def analyze_ipv6_error(address):
    """Analyze IPv6 errors and return helpful message."""
    messages = []
    
    # Check for invalid characters
    if any(c not in '0123456789abcdefABCDEF:' for c in address):
        messages.append('Contains invalid characters (only 0-9, a-f, A-F, : allowed)')
    
    # Check double colon
    if address.count('::') > 1:
        messages.append('Can only have one "::" for zero compression')
    
    # Check for more than 7 colons (excluding ::)
    colons = address.replace('::', 'XX').count(':')
    if colons > 7:
        messages.append('Too many colons (maximum 7 plus one ::)')
    
    if not messages:
        messages.append('Invalid IPv6 address format')
    
    return '; '.join(messages)

def suggest_ip_correction(address):
    """Suggest corrected version of invalid IP address."""
    if '.' in address and ':' not in address:
        # Try to fix IPv4
        parts = address.split('.')
        if len(parts) != 4:
            return None
        
        corrected_parts = []
        for part in parts:
            if not part or not part.isdigit():
                return None
            
            num = int(part)
            if num > 255:
                num = 255
            elif num < 0:
                num = 0
            
            # Remove leading zeros (except for single 0)
            if num == 0:
                corrected_parts.append('0')
            else:
                corrected = str(num).lstrip('0') or '0'
                corrected_parts.append(corrected)
        
        return '.'.join(corrected_parts)
    
    return None

def validate_mac_address(address):
    """
    Validate MAC address with multiple format support.
    
    Returns:
        Dictionary with MAC validation results
    """
    result = {
        'input': address,
        'type': 'MAC Address',
        'is_valid': False,
        'status': 'Invalid',
        'message': '',
        'corrected': None
    }
    
    # Convert to uppercase and remove whitespace
    clean_mac = address.upper().replace(' ', '')
    
    # Define MAC patterns
    patterns = {
        'colon': r'^([0-9A-F]{2}:){5}[0-9A-F]{2}$',
        'hyphen': r'^([0-9A-F]{2}-){5}[0-9A-F]{2}$',
        'period': r'^([0-9A-F]{4}\.){2}[0-9A-F]{4}$',
        'no_sep': r'^[0-9A-F]{12}$',
    }
    
    # Check which pattern matches
    format_name = None
    for name, pattern in patterns.items():
        if re.match(pattern, clean_mac):
            format_name = name
            break
    
    if format_name:
        # Valid MAC address
        result['is_valid'] = True
        result['status'] = 'Valid'
        result['message'] = f'Valid MAC address ({format_name} format)'
        
        # Normalize to colon-separated format
        hex_only = re.sub(r'[^0-9A-F]', '', clean_mac)
        normalized = ':'.join(hex_only[i:i+2] for i in range(0, 12, 2))
        result['corrected'] = normalized
        
        # Add special MAC info
        if normalized == 'FF:FF:FF:FF:FF:FF':
            result['message'] += ' (Broadcast address)'
        elif int(hex_only[:2], 16) & 0x01:
            result['message'] += ' (Multicast address)'
        else:
            result['message'] += ' (Unicast address)'
            
        # Try to identify vendor (simplified)
        vendor = identify_mac_vendor(hex_only[:6])
        if vendor:
            result['message'] += f' - Possible vendor: {vendor}'
            
    else:
        # Invalid MAC
        result['message'] = analyze_mac_error(clean_mac)
        result['corrected'] = suggest_mac_correction(clean_mac)
    
    return result

def analyze_mac_error(mac):
    """Analyze MAC address errors."""
    # Remove separators
    hex_only = re.sub(r'[^0-9A-F]', '', mac)
    
    if len(hex_only) < 12:
        return f'Too few hex digits: {len(hex_only)} found, 12 required'
    elif len(hex_only) > 12:
        return f'Too many hex digits: {len(hex_only)} found, 12 maximum'
    
    # Check for invalid characters
    invalid = re.findall(r'[^0-9A-F:-.]', mac)
    if invalid:
        return f'Invalid characters: {set(invalid)}'
    
    return 'Invalid MAC address format'

def suggest_mac_correction(mac):
    """Suggest corrected MAC address."""
    # Extract hex characters
    hex_chars = re.findall(r'[0-9A-F]', mac.upper())
    
    if len(hex_chars) >= 6:  # Need at least 6 hex digits
        # Take up to 12 characters, pad with zeros if needed
        hex_str = ''.join(hex_chars[:12]).ljust(12, '0')
        return ':'.join(hex_str[i:i+2] for i in range(0, 12, 2))
    
    return None

def identify_mac_vendor(oui):
    """Identify vendor from OUI (first 3 bytes)."""
    # Common OUIs (simplified for demo)
    vendors = {
        '000C29': 'VMware',
        '001C14': 'Dell',
        '001A11': 'Apple',
        '0050F2': 'Microsoft',
        '080027': 'Oracle VirtualBox',
        '525400': 'QEMU',
        '00005E': 'IANA',
        '0000C0': 'Western Digital',
        '000142': 'Cisco',
        '00163E': 'Huawei',
        '001B67': 'HP',
        '00219B': 'Intel',
    }
    
    oui_clean = oui.upper()
    return vendors.get(oui_clean[:6]) or vendors.get(oui_clean)

def generate_random_address(address_type='all'):
    """
    Generate a random IP or MAC address.
    
    Args:
        address_type: 'ipv4', 'ipv6', 'mac', or 'all' (random choice)
    
    Returns:
        Dictionary with generated address and type
    """
    if address_type == 'all':
        address_type = random.choice(['ipv4', 'ipv6', 'mac'])
    
    if address_type == 'ipv4':
        # Generate random IPv4 address
        octets = [str(random.randint(0, 255)) for _ in range(4)]
        address = '.'.join(octets)
        
        # Make some addresses special types
        choice = random.random()
        if choice < 0.2:  # 20% private addresses
            private_ranges = [
                ['10', str(random.randint(0, 255)), str(random.randint(0, 255)), str(random.randint(1, 254))],
                ['172', str(random.randint(16, 31)), str(random.randint(0, 255)), str(random.randint(1, 254))],
                ['192', '168', str(random.randint(0, 255)), str(random.randint(1, 254))]
            ]
            address = '.'.join(random.choice(private_ranges))
        elif choice < 0.25:  # 5% loopback
            address = '127.0.0.1'
        elif choice < 0.3:  # 5% multicast
            address = f'224.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}'
        
    elif address_type == 'ipv6':
        # Generate random IPv6 address
        hex_groups = []
        for _ in range(8):
            hex_groups.append(format(random.randint(0, 65535), '04x'))
        
        # Apply zero compression sometimes
        if random.random() < 0.3:
            # Randomly compress some zeros
            start = random.randint(0, 6)
            length = random.randint(1, 7 - start)
            hex_groups[start:start+length] = ['']
            address = ':'.join(hex_groups).replace(':::', '::').replace(':::', '::')
        else:
            address = ':'.join(hex_groups)
        
        # Make some addresses special types
        choice = random.random()
        if choice < 0.15:  # 15% link-local
            address = f'fe80::{format(random.randint(0, 65535), "04x")}:{format(random.randint(0, 65535), "04x")}:{format(random.randint(0, 65535), "04x")}:{format(random.randint(0, 65535), "04x")}'
        elif choice < 0.2:  # 5% loopback
            address = '::1'
        elif choice < 0.25:  # 5% unique local
            address = f'fd{format(random.randint(0, 255), "02x")}:{format(random.randint(0, 65535), "04x")}::1'
        
    elif address_type == 'mac':
        # Generate random MAC address
        hex_chars = []
        for i in range(6):
            if i == 0:
                # First octet: set unicast/multicast and global/local bits
                first_byte = random.randint(0, 255)
                # Ensure it's not all zeros or all ones
                if first_byte == 0 or first_byte == 255:
                    first_byte = random.randint(1, 254)
                hex_chars.append(format(first_byte, '02x'))
            else:
                hex_chars.append(format(random.randint(0, 255), '02x'))
        
        # Choose random format
        formats = [
            ':'.join(hex_chars),  # Colon
            '-'.join(hex_chars),  # Hyphen
            '.'.join([''.join(hex_chars[i:i+2]) for i in range(0, 6, 2)]),  # Period
            ''.join(hex_chars)    # No separator
        ]
        address = random.choice(formats)
    
    return {
        'address': address,
        'type': address_type.upper()
    }