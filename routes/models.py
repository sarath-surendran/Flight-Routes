from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.urls import reverse


class Airport(models.Model):
    code = models.CharField(
        max_length=10,
        unique=True,
        db_index=True,
        help_text="Unique airport code (e.g., JFK, LAX, DEL)"
    )
    name = models.CharField(
        max_length=200,
        blank=True,
        help_text="Full airport name (optional)"
    )
    
    # Tree Structure
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        help_text="Parent airport in the tree structure"
    )
    position = models.CharField(
        max_length=10,
        choices=[
            ('left', 'Left Child'),
            ('right', 'Right Child'),
            ('root', 'Root Node')
        ],
        default='root',
        help_text="Position relative to parent"
    )
    
    # Route Information
    duration = models.FloatField(
        validators=[MinValueValidator(0.0)],
        null=True,
        blank=True,
        help_text="Distance/duration from parent airport in km"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['code']
        verbose_name = 'Airport'
        verbose_name_plural = 'Airports'
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['parent', 'position']),
        ]
    
    def __str__(self):
        if self.name:
            return f"{self.code} - {self.name}"
        return self.code
    
    def clean(self):
        """Validate model constraints"""
        super().clean()
        
        # Root node should not have parent or duration
        if self.position == 'root':
            if self.parent is not None:
                raise ValidationError("Root node cannot have a parent")
            if self.duration is not None:
                raise ValidationError("Root node should not have duration")
        
        # Non-root nodes must have parent and duration
        if self.position in ['left', 'right']:
            if self.parent is None:
                raise ValidationError(f"{self.position.title()} child must have a parent")
            if self.duration is None or self.duration <= 0:
                raise ValidationError(f"{self.position.title()} child must have a positive duration")
            
            # Check if parent already has a child in this position
            existing = Airport.objects.filter(
                parent=self.parent,
                position=self.position
            ).exclude(pk=self.pk)
            
            if existing.exists():
                raise ValidationError(
                    f"Parent {self.parent.code} already has a {self.position} child"
                )
        
        # Prevent circular references
        if self.parent:
            current = self.parent
            while current:
                if current.pk == self.pk:
                    raise ValidationError("Circular reference detected.")
                current = current.parent
    
    def save(self, *args, **kwargs):
        """Override save to run validation"""
        self.full_clean()
        super().save(*args, **kwargs)
    
    def get_left_child(self):
        """Get the left child airport or None"""
        return Airport.objects.filter(parent=self, position='left').first()
    
    def get_right_child(self):
        """Get the right child airport or None"""
        return Airport.objects.filter(parent=self, position='right').first()
    
    def get_children(self):
        """Get both children as a list"""
        return list(self.children.all())
    
    def has_children(self):
        """Check if airport has any children"""
        return self.children.exists()
    
    def can_delete(self):
        """
        Check if airport can be safely deleted (Leaf Node).
        """
        return not self.has_children()
    
    def get_root(self):
        """Traverse up to find the root airport"""
        current = self
        while current.parent:
            current = current.parent
        return current
    
    def get_depth(self):
        """Calculate the depth/level of this node)"""
        depth = 0
        current = self
        while current.parent:
            depth += 1
            current = current.parent
        return depth
    
    def get_subtree_size(self):
        """Count total nodes in subtree including self"""
        count = 1
        left = self.get_left_child()
        right = self.get_right_child()
        
        if left:
            count += left.get_subtree_size()
        if right:
            count += right.get_subtree_size()
        
        return count
    
    def get_path_from_root(self):
        """Get list of airports from root to this node"""
        path = []
        current = self
        while current:
            path.insert(0, current)
            current = current.parent
        return path
    
    def get_absolute_url(self):
        """Get URL for this airport's detail/edit page"""
        return reverse('edit_route', kwargs={'pk': self.pk})
    
    def get_delete_url(self):
        """Get URL for delete confirmation page"""
        return reverse('delete_route', kwargs={'pk': self.pk})
