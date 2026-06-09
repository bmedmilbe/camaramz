from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType
from django.core.validators import MinValueValidator
from django.db import models

# --- REUSABLE MEDIA UTILITIES ---


class ServiceImage(models.Model):
    """
    Stores multiple images for a single service to support
    nested gallery URLs dynamically across any catalog type.
    """

    image = models.ImageField(upload_to="services/gallery/%Y/%m/")
    alt_text = models.CharField(
        max_length=255, blank=True, help_text="SEO friendly description"
    )

    # Generic Link fields that connect this table to any concrete service model
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        related_name="gallery_images",
        null=True,
        blank=True,
    )
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey("content_type", "object_id")

    def __str__(self):
        return f"Gallery Image {self.id} ({self.content_type.model})"


# --- MODEL MANAGERS FOR OPTIMIZED DB RETRIEVAL ---


class ServiceManager(models.Manager):
    """Unified manager that automatically handles vendor \
    lookups and prefetches galleries. """

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related("vendor")
            .prefetch_related("gallery", "reviews")
        )


# --- VENDOR & ABSTRACT BASE MODEL ---


class Vendor(models.Model):
    """Ties marketplace entities back to a specific operator."""

    company_name = models.CharField(max_length=255)
    is_verified = models.BooleanField(default=False)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=20)
    logo = models.ImageField(upload_to="vendors/logos/", null=True, blank=True)

    def __str__(self):
        return self.company_name


class BaseService(models.Model):
    """Abstract model to share common fields across services."""

    vendor = models.ForeignKey(
        Vendor, on_delete=models.CASCADE, related_name="%(class)s_services"
    )
    name = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    image = models.ImageField(
        upload_to="services/covers/%Y/%m/", help_text="Main cover image"
    )
    is_active = models.BooleanField(default=True)
    slug = models.SlugField(unique=True, blank=True)

    # Reverse generic relation shortcut: enables 'service.gallery.all()' everywhere
    gallery = GenericRelation(ServiceImage)
    reviews = GenericRelation("order.Review", related_name="services")
    # Attach the optimized lookup manager to all concrete subclasses
    objects = ServiceManager()

    class Meta:
        abstract = True

    def __str__(self):
        return self.name





class Expedition(BaseService):
    specialization = models.CharField(max_length=255)
    badge_tags = models.CharField(max_length=255)
    mastery_text = models.TextField()

    languages = models.CharField(max_length=255, default="EN")





class Stay(BaseService):
    category = models.CharField(max_length=100)
    location_detail = models.CharField(max_length=255)
    amenities = models.TextField()
    is_house = models.BooleanField(default=False)
    cap = models.IntegerField(default=4)
    rating = models.IntegerField(default=4)


class Restaurant(BaseService):
    subtitle = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    opening_hours = models.CharField(max_length=100)


class Fleet(BaseService):
    vehicle_type = models.CharField(max_length=100)
    transmission = models.CharField(
        max_length=50, choices=[("Automatic", "Automatic"), ("Manual", "Manual")]
    )
    engine = models.CharField(max_length=100)
    features = models.CharField(max_length=255)
    seats = models.IntegerField(default=4)


class Place(BaseService):
    access_type = models.CharField(max_length=100, default="Free Access")
    coordinates = models.CharField(max_length=100, blank=True)


class Stopover(BaseService):
    arrival_city = models.CharField(max_length=100, default="Lisbon")
    pricing_guide_json = models.JSONField(help_text="Store passenger group rates")
    transfer_details = models.TextField()

class Souvenir(BaseService):
    """Model representing local gifts, crafts, and premium products."""

    # Using choices for the category ensures data consistency in the database
    CATEGORY_CHOICES = [
        ("flavors", "Flavors"),
        ("crafts", "Crafts & Art"),
        ("wellness", "Wellness & Beauty"),
        ("apparel", "Apparel & Textiles"),
    ]

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default="flavors",
        help_text="The classification type of the souvenir"
    )

    class Meta:
        verbose_name = "Souvenir"
        verbose_name_plural = "Souvenirs"
        ordering = ["-id"]




class CMSPostShadow(models.Model):
    """
    Read-only shadow map pointing to the shared table populated by cms_project.
    managed = False tells tour_project's migrations engine to completely ignore it.
    """
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255)
    picture = models.FileField(upload_to='mt_api/cms/posts/images/')
    active = models.BooleanField(default=False)
    date = models.DateTimeField()
    featured = models.BooleanField(default=False)
    description = models.TextField(blank=True, null=True)
    text = models.TextField(blank=True, null=True)

    class Meta:
        managed = False  # CRITICAL: Django migrations will never affect this schema

        # MUST match the exact lowercase table name generated by the cms_project
        # Replace 'cms' with the actual app folder name from cms_project if it differs.
        db_table = 'cms_post'

    def __str__(self):
        return self.title

    @property
    def category(self):
        """
        Queries the local TourPostCategory table dynamically.
        If no category is assigned yet, falls back to a default value.
        """
        # Look up the category using the post's unique slug
        mapping = TourPostCategory.objects.filter(post_slug=self.slug).first()
        return mapping.category_name if mapping else "General Eco-Tour"


class TourPostCategory(models.Model):
    """
    A real database table inside tour_project only.
    Maps a category name directly to a shared post slug string.
    """
    # db_index=True makes database lookups incredibly fast
    post_slug = models.SlugField(max_length=255, unique=True, db_index=True)
    category_name = models.CharField(max_length=100)

    class Meta:
        managed = True  # Real table: managed exclusively by tour_project migrations
        verbose_name = "Tour Post Category"
        verbose_name_plural = "Tour Post Categories"

    def __str__(self):
        return f"{self.post_slug} -> {self.category_name}"



