from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Airport
from .forms import (
    AirportRouteForm,
    EditAirportForm,
    SearchNodeForm,
    ShortestPathForm
)
from .utils import (
    get_nth_node_in_subtree,
    find_longest_route,
    find_shortest_path_bfs,
    get_tree_statistics
)


def index(request):
    """
    Homepage displaying overview of the system and statistics.
    """
    airports = Airport.objects.all().select_related('parent')
    roots = airports.filter(position='root')
    stats = get_tree_statistics()
    
    context = {
        'airports': airports,
        'roots': roots,
        'stats': stats,
    }
    return render(request, 'routes/index.html', context)


def add_route(request):
    """
    Create a new airport route.
    """
    if request.method == 'POST':
        form = AirportRouteForm(request.POST)
        if form.is_valid():
            try:
                airport = form.save()
                messages.success(
                    request,
                    f'Airport {airport.code} added successfully!'
                )
                return redirect('index')
            except Exception as e:
                messages.error(
                    request,
                    f'Error adding airport: {str(e)}'
                )
    else:
        form = AirportRouteForm()
    
    existing_airports = Airport.objects.all().order_by('code')
    
    context = {
        'form': form,
        'existing_airports': existing_airports,
    }
    return render(request, 'routes/add_route.html', context)


def edit_route(request, pk):
    """
    Edit an existing airport's information.
    """
    airport = get_object_or_404(Airport, pk=pk)
    
    if request.method == 'POST':
        form = EditAirportForm(request.POST, instance=airport)
        if form.is_valid():
            try:
                form.save()
                messages.success(
                    request,
                    f'Airport {airport.code} updated successfully!'
                )
                return redirect('index')
            except Exception as e:
                messages.error(
                    request,
                    f'Error updating airport: {str(e)}'
                )
    else:
        form = EditAirportForm(instance=airport)
    
    context = {
        'form': form,
        'airport': airport,
    }
    return render(request, 'routes/edit_route.html', context)


def delete_route(request, pk):
    """
    Delete an airport after confirmation.
    """
    airport = get_object_or_404(Airport, pk=pk)
    
    if request.method == 'POST':
        if not airport.can_delete():
            messages.error(
                request,
                f'Cannot delete {airport.code}: This airport has child routes. '
                'Please delete child routes first.'
            )
            return redirect('index')
        
        try:
            code = airport.code
            airport.delete()
            messages.success(
                request,
                f'Airport {code} deleted successfully!'
            )
            return redirect('index')
        except Exception as e:
            messages.error(
                request,
                f'Error deleting airport: {str(e)}'
            )
            return redirect('index')
    
    # Check if can delete
    can_delete = airport.can_delete()
    children = airport.get_children()
    
    context = {
        'airport': airport,
        'can_delete': can_delete,
        'children': children,
    }
    return render(request, 'routes/delete_confirm.html', context)


def search_node(request):
    """
    QUESTION 1: Find the Nth Left or Right Node in an Airport Route
    """
    result = None
    error = None
    form = None
    
    if request.method == 'POST':
        form = SearchNodeForm(request.POST)
        if form.is_valid():
            root = form.cleaned_data['root_airport']
            direction = form.cleaned_data['direction']
            n = form.cleaned_data['n']
            
            try:
                result = get_nth_node_in_subtree(root, direction, n)
                
                if not result:
                    error = (
                        f"Node at position {n} not found in the {direction} "
                        f"subtree of {root.code}. The subtree may have fewer nodes."
                    )
            except Exception as e:
                error = f"Error during search: {str(e)}"
    else:
        form = SearchNodeForm()
    
    context = {
        'form': form,
        'result': result,
        'error': error,
    }
    return render(request, 'routes/search_node.html', context)


def longest_route(request):
    """
    QUESTION 2: Find the Longest Node based on duration in the Airport
    """
    longest = find_longest_route()
    all_routes = Airport.objects.exclude(position='root').order_by('-duration')[:5]
    
    context = {
        'longest': longest,
        'top_routes': all_routes,
    }
    return render(request, 'routes/longest_route.html', context)


def shortest_path(request):
    """
    QUESTION 3: Find the Shortest Path Between Two Airports
    """
    path = None
    total_duration = None
    error = None
    form = None
    
    if request.method == 'POST':
        form = ShortestPathForm(request.POST)
        if form.is_valid():
            start = form.cleaned_data['start_airport']
            end = form.cleaned_data['end_airport']
            
            try:
                path, total_duration = find_shortest_path_bfs(
                    start.code,
                    end.code
                )
                
                if path is None:
                    error = (
                        f"No path found between {start.code} and {end.code}. "
                        "They may be in different tree structures."
                    )
            except Exception as e:
                error = f"Error finding path: {str(e)}"
    else:
        form = ShortestPathForm()
    
    context = {
        'form': form,
        'path': path,
        'total_duration': total_duration,
        'error': error,
    }
    return render(request, 'routes/shortest_path.html', context)
