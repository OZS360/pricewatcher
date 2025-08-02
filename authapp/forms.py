from django import forms
from .models import PCBuild, Component

class PcBuildForm(forms.ModelForm):
    class Meta:
        model = PCBuild
        fields = ['name', 'cpu', 'gpu', 'memory', 'motherboard', 'power', 'pc_case', 'ssd_m2', 'cpu_fan']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '構成名を入力してください'}),
            'cpu': forms.Select(attrs={'class': 'form-select'}),
            'gpu': forms.Select(attrs={'class': 'form-select'}),
            'memory': forms.Select(attrs={'class': 'form-select'}),
            'motherboard': forms.Select(attrs={'class': 'form-select'}),
            'power': forms.Select(attrs={'class': 'form-select'}),
            'pc_case': forms.Select(attrs={'class': 'form-select'}),
            'ssd_m2': forms.Select(attrs={'class': 'form-select'}),
            'cpu_fan': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        budget = kwargs.pop('budget', None)
        super().__init__(*args, **kwargs)
        self.fields['cpu'].queryset = self.filter_by_budget('CPU', budget)
        self.fields['gpu'].queryset = self.filter_by_budget('GPU', budget)
        self.fields['memory'].queryset = self.filter_by_budget('RAM', budget)
        self.fields['motherboard'].queryset = self.filter_by_budget('MB', budget)
        self.fields['power'].queryset = self.filter_by_budget('PSU', budget)
        self.fields['pc_case'].queryset = self.filter_by_budget('CASE', budget)
        self.fields['ssd_m2'].queryset = self.filter_by_budget('SSD_M2', budget)
        self.fields['cpu_fan'].queryset = self.filter_by_budget('CPU_FAN', budget)

    def filter_by_budget(self, category, budget):
        qs = Component.objects.filter(category=category)
        if budget is None:
            return qs
        from django.db.models import Min
        qs = qs.annotate(min_price=Min('price__price')).filter(min_price__lte=budget)
        return qs
