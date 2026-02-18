from django.db import models
from django import forms
from wagtail.models import Page, Orderable
from wagtail.fields import RichTextField, StreamField
from wagtail.admin.panels import FieldPanel, MultiFieldPanel, InlinePanel, FieldRowPanel
from wagtail.snippets.models import register_snippet
from wagtail.search import index
from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock
from modelcluster.fields import ParentalKey, ParentalManyToManyField
from modelcluster.contrib.taggit import ClusterTaggableManager
from taggit.models import TaggedItemBase


# =========================================================
# 1. TAXONOMIES & SNIPPETS (The "Connective Tissue")
# =========================================================

@register_snippet
class Era(models.Model):
    """Time periods (e.g., 'Post-War', 'The Gold Rush')"""
    name = models.CharField(max_length=255)
    start_year = models.IntegerField(null=True, blank=True)
    end_year = models.IntegerField(null=True, blank=True)
    description = models.TextField(blank=True)

    panels = [
        FieldPanel('name'),
        FieldRowPanel([FieldPanel('start_year'), FieldPanel('end_year')]),
        FieldPanel('description'),
    ]

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Eras"


@register_snippet
class GeographicNode(models.Model):
    """Locations (e.g., 'Ellis Island', 'Beirut')"""
    LOCATION_TYPES = [
        ('origin', 'Origin'),
        ('transit', 'Transit Hub'),
        ('destination', 'Destination'),
        ('settlement', 'Settlement'),
    ]

    name = models.CharField(max_length=255)
    type = models.CharField(max_length=50, choices=LOCATION_TYPES)
    coordinates = models.CharField(max_length=255, blank=True, help_text="Lat/Long")

    panels = [
        FieldPanel('name'),
        FieldPanel('type'),
        FieldPanel('coordinates'),
    ]

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Geographic Nodes"


@register_snippet
class Community(models.Model):
    """Cultural Groups (e.g., 'Windrush Generation', 'Huguenot')"""
    name = models.CharField(max_length=255)
    language_code = models.CharField(max_length=10, blank=True, help_text="ISO Code")

    panels = [FieldPanel('name'), FieldPanel('language_code')]

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Communities"


@register_snippet
class Theme(models.Model):
    """Thematic Concepts (e.g., 'Labor', 'Identity')"""
    name = models.CharField(max_length=255)

    panels = [FieldPanel('name')]

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Themes"


@register_snippet
class PersonProfile(models.Model):
    """People: Curators, Donors, Authors"""
    name = models.CharField(max_length=255)
    role = models.CharField(max_length=255, blank=True)
    bio = RichTextField(blank=True)
    image = models.ForeignKey(
        'wagtailimages.Image', on_delete=models.SET_NULL, related_name='+', null=True,
        blank=True
    )

    panels = [
        FieldPanel('name'),
        FieldPanel('role'),
        FieldPanel('image'),
        FieldPanel('bio'),
    ]

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Person Profiles"


# =========================================================
# 2. STREAMFIELDS (Flexible Content Blocks)
# =========================================================

class StoryBlock(blocks.StreamBlock):
    heading = blocks.CharBlock(classname="full title")
    paragraph = blocks.RichTextBlock()
    image = ImageChooserBlock()
    quote = blocks.BlockQuoteBlock()
    audio_clip = blocks.StructBlock([
        ('title', blocks.CharBlock()),
        ('audio_url', blocks.URLBlock()),
        ('transcript', blocks.RichTextBlock()),
    ], icon='media')


# =========================================================
# 3. PAGE MODELS (The Content)
# =========================================================

class MigrationStoryPage(Page):
    """The core narrative content type"""
    # Core Data
    protagonist_name = models.CharField(max_length=255)
    date_arrival = models.DateField(null=True, blank=True)
    intro = models.TextField(blank=True)
    body = StreamField(StoryBlock(), use_json_field=True, blank=True)

    # Relationships (The Graph)
    eras = ParentalManyToManyField('Era', blank=True)
    communities = ParentalManyToManyField('Community', blank=True)
    themes = ParentalManyToManyField('Theme', blank=True)
    journey_start = models.ForeignKey(
        'GeographicNode', null=True, blank=True, on_delete=models.SET_NULL, related_name='journey_starts'
    )
    journey_end = models.ForeignKey(
        'GeographicNode', null=True, blank=True, on_delete=models.SET_NULL, related_name='journey_ends'
    )

    # Media
    portrait = models.ForeignKey(
        'wagtailimages.Image', on_delete=models.SET_NULL, related_name='+', null=True,
        blank=True
    )

    content_panels = Page.content_panels + [
        MultiFieldPanel([
            FieldPanel('protagonist_name'),
            FieldPanel('portrait'),
            FieldPanel('intro'),
            FieldPanel('date_arrival'),
        ], heading="Core Info"),
        FieldPanel('body'),
        MultiFieldPanel([
            FieldPanel('eras', widget=forms.CheckboxSelectMultiple),
            FieldPanel('communities', widget=forms.CheckboxSelectMultiple),
            FieldPanel('themes', widget=forms.CheckboxSelectMultiple),
        ], heading="Taxonomies"),
        MultiFieldPanel([
            FieldPanel('journey_start'),
            FieldPanel('journey_end'),
        ], heading="Journey Data"),
    ]

    search_fields = Page.search_fields + [
        index.SearchField('protagonist_name'),
        index.SearchField('intro'),
        index.SearchField('body'),
    ]

    def get_context(self, request):
        context = super().get_context(request)
        first_era = self.eras.first()
        first_theme = self.themes.first()
        if first_era:
            context['related_era_stories'] = MigrationStoryPage.objects.filter(
                eras=first_era
            ).live().exclude(pk=self.pk).distinct()[:3]
            context['era_artifacts'] = ArtifactPage.objects.filter(
                eras=first_era
            ).live().distinct()[:3]
        if first_theme:
            context['related_themed_stories'] = MigrationStoryPage.objects.filter(
                themes=first_theme
            ).live().exclude(pk=self.pk).distinct()[:3]
        return context

    class Meta:
        verbose_name = "Migration Story"
        verbose_name_plural = "Migration Stories"


class ArtifactPage(Page):
    """Digital Object from the Collection"""
    accession_number = models.CharField(max_length=100)
    physical_description = models.TextField(blank=True)
    provenance = RichTextField(blank=True)

    # 3D/Zoom Viewer Code (Embed)
    viewer_embed_code = models.TextField(blank=True, help_text="Paste Sketchfab/IIIF code here")

    # Relationships
    related_story = models.ForeignKey(
        'MigrationStoryPage', null=True, blank=True, on_delete=models.SET_NULL,
        related_name='artifacts'
    )
    themes = ParentalManyToManyField('Theme', blank=True)
    eras = ParentalManyToManyField('Era', blank=True)

    content_panels = Page.content_panels + [
        FieldPanel('accession_number'),
        FieldPanel('viewer_embed_code'),
        FieldPanel('physical_description'),
        FieldPanel('provenance'),
        FieldPanel('related_story'),
        FieldPanel('themes', widget=forms.CheckboxSelectMultiple),
        FieldPanel('eras', widget=forms.CheckboxSelectMultiple),
    ]

    search_fields = Page.search_fields + [
        index.SearchField('accession_number'),
        index.SearchField('physical_description'),
        index.SearchField('provenance'),
    ]

    def get_context(self, request):
        context = super().get_context(request)
        first_era = self.eras.first()
        first_theme = self.themes.first()
        if first_era:
            context['related_era_artifacts'] = ArtifactPage.objects.filter(
                eras=first_era
            ).live().exclude(pk=self.pk).distinct()[:3]
            context['related_era_stories'] = MigrationStoryPage.objects.filter(
                eras=first_era
            ).live().distinct()[:3]
        if first_theme:
            context['related_themed_artifacts'] = ArtifactPage.objects.filter(
                themes=first_theme
            ).live().exclude(pk=self.pk).distinct()[:3]
        return context

    class Meta:
        verbose_name = "Artifact"
        verbose_name_plural = "Artifacts"


class ExhibitionPage(Page):
    """Temporary or Permanent Exhibitions"""
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    gallery_location = models.CharField(max_length=255)
    body = StreamField(StoryBlock(), use_json_field=True, blank=True)

    # Dynamic Linking
    related_themes = ParentalManyToManyField('Theme', blank=True)

    content_panels = Page.content_panels + [
        FieldRowPanel([FieldPanel('start_date'), FieldPanel('end_date')]),
        FieldPanel('gallery_location'),
        FieldPanel('body'),
        FieldPanel('related_themes', widget=forms.CheckboxSelectMultiple),
    ]

    search_fields = Page.search_fields + [
        index.SearchField('gallery_location'),
        index.SearchField('body'),
    ]

    def get_context(self, request):
        # Dynamic Logic: Automatically fetch stories that match this exhibition's themes
        context = super().get_context(request)
        if self.related_themes.exists():
            context['related_stories'] = MigrationStoryPage.objects.filter(
                themes__in=self.related_themes.all()
            ).live().distinct()[:3]
        return context

    class Meta:
        verbose_name = "Exhibition"
        verbose_name_plural = "Exhibitions"


# Index pages for organizing content
class StoriesIndexPage(Page):
    """Index page for listing all migration stories"""
    intro = RichTextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel('intro'),
    ]

    def get_context(self, request):
        context = super().get_context(request)
        context['stories'] = MigrationStoryPage.objects.live().child_of(self).order_by('-first_published_at')
        return context

    class Meta:
        verbose_name = "Stories Index Page"


class ArtifactsIndexPage(Page):
    """Index page for listing all artifacts"""
    intro = RichTextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel('intro'),
    ]

    def get_context(self, request):
        context = super().get_context(request)
        context['artifacts'] = ArtifactPage.objects.live().child_of(self).order_by('-first_published_at')
        return context

    class Meta:
        verbose_name = "Artifacts Index Page"


class ExhibitionsIndexPage(Page):
    """Index page for listing all exhibitions"""
    intro = RichTextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel('intro'),
    ]

    def get_context(self, request):
        context = super().get_context(request)
        context['exhibitions'] = ExhibitionPage.objects.live().child_of(self).order_by('-start_date')
        return context

    class Meta:
        verbose_name = "Exhibitions Index Page"


class MuseumHomePage(Page):
    """The main landing page for the Migration Museum site"""
    hero_title = models.CharField(max_length=255, default="Migration Museum")
    hero_intro = models.TextField(blank=True)
    about_text = RichTextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel('hero_title'),
        FieldPanel('hero_intro'),
        FieldPanel('about_text'),
    ]

    def get_context(self, request):
        context = super().get_context(request)
        context['featured_stories'] = MigrationStoryPage.objects.live().order_by('-first_published_at')[:3]
        context['current_exhibitions'] = ExhibitionPage.objects.live().order_by('-start_date')[:3]
        context['recent_artifacts'] = ArtifactPage.objects.live().order_by('-first_published_at')[:4]
        context['all_themes'] = Theme.objects.all()
        context['all_eras'] = Era.objects.all()
        return context

    class Meta:
        verbose_name = "Museum Home Page"
