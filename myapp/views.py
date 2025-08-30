from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Supply, Constructor, Selection
from .forms import SupplySelectionForm



# myapp/views.py
from django.http import HttpResponse
from openpyxl import Workbook
from io import BytesIO

@login_required
def home(request):
    # Get or create constructor for logged-in user
    constructor, created = Constructor.objects.get_or_create(user=request.user)

    supplies = Supply.objects.all()

    if request.method == "POST":
        form = SupplySelectionForm(request.POST, supplies=supplies)
        if form.is_valid():
            # Delete previous selections
            Selection.objects.filter(constructor=constructor).delete()
            # Save new selections
            for supply in supplies:
                qty = form.cleaned_data.get(f'supply_{supply.id}', 0) or 0
                if qty > 0:
                    Selection.objects.create(constructor=constructor, supply=supply, quantity=qty)
            return redirect('home')
    else:
        form = SupplySelectionForm(supplies=supplies)

    current_selections = Selection.objects.filter(constructor=constructor)
    selection_dict = {sel.supply.id: sel.quantity for sel in current_selections}

    return render(request, "myapp/home.html", {
        "form": form,
        "selection_dict": selection_dict,
        "supplies": supplies,  # <-- Pass supplies to template here
    })




def download_excel_template(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "Supplies Template"

    ws.append(["Supply Name", "Quantity"])

    example_supplies = ["Cement", "Bricks", "Steel Rods", "Sand", "Wood"]
    for supply in example_supplies:
        ws.append([supply, ""])

    # Guardar en memoria con BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)

    # Preparar respuesta HTTP con el archivo Excel
    response = HttpResponse(
        output.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = 'attachment; filename="supply_template.xlsx"'
    return response


from django.db.models import Sum
from django.template.response import TemplateResponse
from .models import Selection, Supply

def pooled_orders_view(request):
    pooled_data = (
        Selection.objects
        .values('supply', 'supply__name')
        .annotate(total_quantity=Sum('quantity'))
        .order_by('supply__name')
    )

    # Prepare data with tiered pricing
    pooled_with_prices = []

    for item in pooled_data:
        supply = Supply.objects.get(pk=item['supply'])
        total_qty = item['total_quantity']

        # Find best price tier for this quantity
        applicable_tier = supply.price_tiers.filter(min_quantity__lte=total_qty).order_by('-min_quantity').first()

        if applicable_tier:
            effective_price = applicable_tier.price_per_unit
        else:
            effective_price = supply.unit_price  # fallback

        pooled_with_prices.append({
            'name': item['supply__name'],
            'quantity': total_qty,
            'price': effective_price,
            'total_cost': effective_price * total_qty,
        })

    return TemplateResponse(request, "admin/pooled_orders.html", {
        'title': "Pooled Order Summary",
        'pooled_data': pooled_with_prices,
    })
