import geocoder

class LocationService:
    def __init__(self):
        pass

    def get_current_location(self):
        """Get current location using IP geolocation."""
        try:
            # 'me' uses IP address
            g = geocoder.ip('me')
            
            if g.ok:
                return {
                    'latitude': g.latlng[0],
                    'longitude': g.latlng[1],
                    'address': g.address,
                    'city': g.city,
                    'country': g.country
                }
            else:
                return self._get_fallback_location()
        except Exception as e:
            print(f"Location error: {e}")
            return self._get_fallback_location()

    def _get_fallback_location(self):
        return {
            'latitude': 0.0,
            'longitude': 0.0,
            'address': 'Location Unavailable (GPS Signal Lost)',
            'city': 'Unknown',
            'country': 'Unknown'
        }
