from django.shortcuts import render, redirect
from django.contrib import messages
from amadeus import Client, ResponseError
import os
from datetime import datetime

# Amadeus client
amadeus = Client(
    client_id=os.environ.get('AMADEUS_CLIENT_ID'),
    client_secret=os.environ.get('AMADEUS_CLIENT_SECRET'),
    hostname='test'
)

def search_flight(request):
    """Display flight search form"""
    if request.method == 'POST':
        # Get form data
        origin = request.POST.get('origin')
        destination = request.POST.get('destination')
        departure_date = request.POST.get('departure_date')
        return_date = request.POST.get('return_date', '')
        adults = request.POST.get('adults', '1')
        trip_type = request.POST.get('trip_type', 'one-way')
        
        request.session['search_params'] = {
            'origin': origin,
            'destination': destination,
            'departure_date': departure_date,
            'return_date': return_date,
            'adults': adults,
            'trip_type': trip_type
        }
        
        return redirect('flight_results')
    
    return render(request, 'flights/search_flight.html')


def flight_results(request):
    """Display flight search results from Amadeus API"""
    search_params = request.session.get('search_params')
    
    if not search_params:
        messages.error(request, 'Please perform a search first.')
        return redirect('search_flight')
    
    try:
        response = amadeus.shopping.flight_offers_search.get(
            originLocationCode=search_params['origin'],
            destinationLocationCode=search_params['destination'],
            departureDate=search_params['departure_date'],
            adults=search_params['adults'],
            max=10 
        )
        
        flights = response.data

        formatted_flights = []
        for flight in flights:
            flight_info = {
                'id': flight['id'],
                'price': flight['price']['total'],
                'currency': flight['price']['currency'],
                'itineraries': []
            }
            
            for itinerary in flight['itineraries']:
                segments = []
                for segment in itinerary['segments']:
                    segments.append({
                        'carrier_code': segment['carrierCode'],
                        'flight_number': segment['number'],
                        'departure': {
                            'airport': segment['departure']['iataCode'],
                            'time': segment['departure']['at']
                        },
                        'arrival': {
                            'airport': segment['arrival']['iataCode'],
                            'time': segment['arrival']['at']
                        },
                        'duration': segment['duration']
                    })
                
                flight_info['itineraries'].append({
                    'duration': itinerary['duration'],
                    'segments': segments
                })
            
            formatted_flights.append(flight_info)
        
        context = {
            'flights': formatted_flights,
            'search_params': search_params
        }
        
        return render(request, 'flights/flight_results.html', context)
        
    except ResponseError as error:
        messages.error(request, f'Error searching flights: {error}')
        return redirect('search_flight')


def flight_booking(request, flight_id):
    """Display booking form for selected flight"""
    if request.method == 'POST':
        # Passenger information
        passenger_name = request.POST.get('passenger_name')
        passport_number = request.POST.get('passport_number')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        
        messages.success(request, f'Booking confirmed for {passenger_name}!')
        return redirect('booking_confirmation')
    
    search_params = request.session.get('search_params')
    
    context = {
        'flight_id': flight_id,
        'search_params': search_params
    }
    
    return render(request, 'flights/flight_booking.html', context)


def booking_confirmation(request):
    """Display booking confirmation"""
    return render(request, 'flights/booking_confirmation.html')