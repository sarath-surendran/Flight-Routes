from django import forms
from django.core.exceptions import ValidationError
from .models import Airport


class AirportRouteForm(forms.ModelForm):
    """
    Form for creating new airport routes.
    """
    
    class Meta:
        model = Airport
        fields = ['code', 'name', 'parent', 'position', 'duration']
        widgets = {
            'code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., JFK, LAX',
                'maxlength': '10'
            }),
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Full airport name'
            }),
            'parent': forms.Select(attrs={
                'class': 'form-control'
            }),
            'position': forms.Select(attrs={
                'class': 'form-control'
            }),
            'duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Distance in km',
                'min': '0',
                'step': '0.1'
            }),
        }
        help_texts = {
            'code': 'Unique airport identifier',
            'name': 'Optional: Full name of the airport',
            'parent': 'Select parent airport (leave empty for root)',
            'position': 'Position relative to parent',
            'duration': 'Distance/duration from parent in kilometers'
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Make parent optional (for root nodes)
        self.fields['parent'].required = False
        self.fields['duration'].required = False
        
        # Filter parent choices to show only airports that can have children
        if 'parent' in self.fields:
            self.fields['parent'].queryset = Airport.objects.all().order_by('code')
    
    def clean(self):
        cleaned_data = super().clean()
        parent = cleaned_data.get('parent')
        position = cleaned_data.get('position')
        duration = cleaned_data.get('duration')
        
        # Validation for root nodes
        if position == 'root':
            if parent is not None:
                raise ValidationError("Root node cannot have a parent")
            if duration is not None:
                cleaned_data['duration'] = None  # Clear duration for root
        
        # Validation for child nodes
        elif position in ['left', 'right']:
            if parent is None:
                raise ValidationError(f"{position.title()} child must have a parent airport")
            if duration is None or duration <= 0:
                raise ValidationError(f"{position.title()} child must have a positive duration")
            
            # Check if parent already has a child in this position
            existing = Airport.objects.filter(
                parent=parent,
                position=position
            )
            
            # Exclude current instance if editing
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            
            if existing.exists():
                raise ValidationError(
                    f"Parent airport '{parent.code}' already has a {position} child. "
                    f"Please choose a different parent or position."
                )
        
        return cleaned_data


class EditAirportForm(forms.ModelForm):
    """
    Form for editing existing airport information.
    """
    
    class Meta:
        model = Airport
        fields = ['name', 'duration']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Full airport name'
            }),
            'duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Distance in km',
                'min': '0',
                'step': '0.1'
            }),
        }
        help_texts = {
            'name': 'Update the full name of the airport',
            'duration': 'Update distance/duration from parent airport'
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Make duration optional for root nodes
        if self.instance and self.instance.position == 'root':
            self.fields['duration'].disabled = True
            self.fields['duration'].help_text = 'Root nodes do not have duration'


class SearchNodeForm(forms.Form):
    """
    Form for searching the Nth node in a specific direction.
    """
    
    root_airport = forms.ModelChoiceField(
        queryset=Airport.objects.filter(position='root'),
        widget=forms.Select(attrs={'class': 'form-control'}),
        help_text='Select the root airport to start search from'
    )
    direction = forms.ChoiceField(
        choices=[
            ('left', 'Left Subtree'),
            ('right', 'Right Subtree')
        ],
        widget=forms.Select(attrs={'class': 'form-control'}),
        help_text='Choose which subtree to search'
    )
    n = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter position (e.g., 1 for first node)'
        }),
        help_text='Position of node to find (1 for first, 2 for second, etc.)'
    )


class ShortestPathForm(forms.Form):
    """
    Form for finding shortest path between two airports.
    """
    
    start_airport = forms.ModelChoiceField(
        queryset=Airport.objects.all().order_by('code'),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Start Airport',
        help_text='Select starting airport'
    )
    end_airport = forms.ModelChoiceField(
        queryset=Airport.objects.all().order_by('code'),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Destination Airport',
        help_text='Select destination airport'
    )
    
    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_airport')
        end = cleaned_data.get('end_airport')
        
        if start and end and start == end:
            raise ValidationError("Start and destination airports must be different")
        
        return cleaned_data

