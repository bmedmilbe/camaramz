# filters.py
import django_filters

from .models import Expedition


class ExpeditionFilter(django_filters.FilterSet):
    specialization = django_filters.CharFilter(
        field_name="specialization",
        lookup_expr="iexact"
    )

    class Meta:
        model = Expedition
        fields = ["specialization"]
