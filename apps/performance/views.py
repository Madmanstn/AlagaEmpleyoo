from django.shortcuts import render

def performance_view(request):
    return render(request, 'performance/kpi_list.html')