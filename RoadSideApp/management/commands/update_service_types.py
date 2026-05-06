from django.core.management.base import BaseCommand
from RoadSideApp.models import ServiceType

class Command(BaseCommand):
    help = 'Updates service types'

    def handle(self, *args, **kwargs):
        # Remove Electrical Services if it exists
        ServiceType.objects.filter(name='Electrical Services').delete()
        
        # Create or update service types
        service_types = [
            'Mechanic',
            'Puncture Repair',
            'Fuel Supply',
            'Towing'
        ]
        
        for service_type in service_types:
            ServiceType.objects.get_or_create(name=service_type)
            self.stdout.write(f'Created/Updated service type: {service_type}')
