from collections import deque

from django.http import HttpResponse
from django.shortcuts import render
from django.views import View


class WelcomeView(View):
    def get(self, request, *args, **kwargs):
        return HttpResponse('<h2>Welcome to the Hypercar Service!</h2>')


class MenuView(View):
    def get(self, request):
        return render(request, 'menu.html')


# Global queues
line_of_cars = {
    'change_oil': deque(),
    'inflate_tires': deque(),
    'diagnostic': deque(),
}

# Global ticket counter
ticket_number = 0

# Service times
SERVICE_TIMES = {
    'change_oil': 2,
    'inflate_tires': 5,
    'diagnostic': 30,
}

next_ticket = None

class TicketView(View):
    service = None  # will be set in subclasses

    def get(self, request):
        global ticket_number

        ticket_number += 1
        line_of_cars[self.service].append(ticket_number)

        # Calculate waiting time
        wait_time = 0

        if self.service == 'change_oil':
            # Only oil-change customers ahead
            wait_time = len(line_of_cars['change_oil']) - 1
            wait_time *= SERVICE_TIMES['change_oil']

        elif self.service == 'inflate_tires':
            # All oil-change customers + tire customers ahead
            wait_time = len(line_of_cars['change_oil']) * SERVICE_TIMES['change_oil']
            wait_time += (len(line_of_cars['inflate_tires']) - 1) * SERVICE_TIMES['inflate_tires']

        elif self.service == 'diagnostic':
            # All oil-change + all tire + diagnostic customers ahead
            wait_time = len(line_of_cars['change_oil']) * SERVICE_TIMES['change_oil']
            wait_time += len(line_of_cars['inflate_tires']) * SERVICE_TIMES['inflate_tires']
            wait_time += (len(line_of_cars['diagnostic']) - 1) * SERVICE_TIMES['diagnostic']

        html = (
            f"<div>Your number is {ticket_number}</div>"
            f"<div>Please wait around {wait_time} minutes</div>"
        )
        return HttpResponse(html)


class ChangeOilView(TicketView):
    service = 'change_oil'


class InflateTiresView(TicketView):
    service = 'inflate_tires'


class DiagnosticView(TicketView):
    service = 'diagnostic'


from django.shortcuts import render, redirect
from django.views import View


class OperatorMenuView(View):
    def get(self, request):
        context = {
            'oil': len(line_of_cars['change_oil']),
            'tires': len(line_of_cars['inflate_tires']),
            'diag': len(line_of_cars['diagnostic']),
        }
        return render(request, 'processing.html', context)

    def post(self, request):
        global next_ticket
        # Determine next ticket by priority
        if line_of_cars['change_oil']:
            next_ticket = line_of_cars['change_oil'].popleft()
        elif line_of_cars['inflate_tires']:
            next_ticket = line_of_cars['inflate_tires'].popleft()
        elif line_of_cars['diagnostic']:
            next_ticket = line_of_cars['diagnostic'].popleft()
        else:
            next_ticket = None
        return redirect('/next')

class NextTicketView(View):
    def get(self, request):
        if next_ticket is None:
            return HttpResponse("<div>Waiting for the next client</div>")
        return HttpResponse(f"<div>Ticket #{next_ticket}</div>")
