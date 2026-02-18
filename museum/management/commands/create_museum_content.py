"""
Management command to populate the Migration Museum Wagtail site with rich sample content.
Run: python manage.py create_museum_content
"""
import datetime
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from wagtail.models import Page, Site

from museum.models import (
    Era, GeographicNode, Community, Theme,
    MigrationStoryPage, ArtifactPage, ExhibitionPage,
    StoriesIndexPage, ArtifactsIndexPage, ExhibitionsIndexPage,
    MuseumHomePage,
)


class Command(BaseCommand):
    help = 'Populate the Migration Museum with rich sample content'

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING('\n=== Migration Museum Content Builder ===\n'))

        self._create_superuser()
        eras, communities, themes, nodes = self._create_taxonomies()
        self._create_page_tree(eras, communities, themes, nodes)

        self.stdout.write(self.style.SUCCESS('\n✓ All done! Visit http://127.0.0.1:8000 to see the site.'))
        self.stdout.write('  Admin: http://127.0.0.1:8000/admin/  (admin / museum2024)\n')

    # ──────────────────────────────────────────────────────────────────
    # SUPERUSER
    # ──────────────────────────────────────────────────────────────────
    def _create_superuser(self):
        User = get_user_model()
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@museum.example.com', 'museum2024')
            self.stdout.write(self.style.SUCCESS('✓ Superuser created  (admin / museum2024)'))
        else:
            self.stdout.write('  Superuser already exists.')

    # ──────────────────────────────────────────────────────────────────
    # TAXONOMIES
    # ──────────────────────────────────────────────────────────────────
    def _create_taxonomies(self):
        self.stdout.write(self.style.MIGRATE_HEADING('\nCreating taxonomies…'))

        # ERAS
        eras_data = [
            ('The Windrush Era', 1948, 1971,
             'The period following the arrival of HMT Empire Windrush in 1948, marking the beginning of large-scale Caribbean migration to Britain. Named after the ship that brought 492 passengers from Jamaica, Trinidad and other Caribbean islands.'),
            ('Post-War Reconstruction', 1945, 1965,
             'Britain actively recruited workers from Commonwealth countries to rebuild after World War II. Factories, hospitals, and transport networks were staffed by migrants from the Caribbean, South Asia, and Ireland.'),
            ('Economic Migration', 1965, 1985,
             'A period of continued migration driven by economic opportunity, following the Commonwealth Immigrants Acts. South Asian communities established significant presences in cities like Leicester, Bradford and Birmingham.'),
            ('The Ugandan Asian Crisis', 1972, 1975,
             'Idi Amin\'s expulsion of Uganda\'s Asian population in August 1972 forced approximately 27,000 British passport holders to seek refuge in the UK within 90 days, in what became one of the largest forced migrations of the 20th century.'),
            ('Refugee & Asylum Era', 1990, 2010,
             'Conflicts in Somalia, Bosnia, Kosovo, Iraq, and Afghanistan drove millions from their homes. Britain received significant numbers of refugees, reshaping the country\'s cultural landscape and challenging notions of belonging.'),
            ('Contemporary Migration', 2004, None,
             'EU enlargement in 2004 brought significant migration from Eastern Europe, particularly Poland. Globalisation, climate change, and ongoing conflicts continue to drive migration in complex, interconnected ways.'),
        ]
        eras = {}
        for name, start, end, desc in eras_data:
            era, _ = Era.objects.get_or_create(
                name=name,
                defaults={'start_year': start, 'end_year': end, 'description': desc}
            )
            eras[name] = era
        self.stdout.write(f'  ✓ {len(eras)} Eras')

        # GEOGRAPHIC NODES
        nodes_data = [
            ('Kingston, Jamaica', 'origin', '17.9970° N, 76.7936° W'),
            ('Bridgetown, Barbados', 'origin', '13.0975° N, 59.6167° W'),
            ('Port of Spain, Trinidad', 'origin', '10.6549° N, 61.5019° W'),
            ('Mumbai (Bombay), India', 'origin', '19.0760° N, 72.8777° E'),
            ('Lahore, Pakistan', 'origin', '31.5204° N, 74.3587° E'),
            ('Dhaka, Bangladesh', 'origin', '23.8103° N, 90.4125° E'),
            ('Nairobi, Kenya', 'origin', '1.2921° S, 36.8219° E'),
            ('Kampala, Uganda', 'origin', '0.3476° N, 32.5825° E'),
            ('Dublin, Ireland', 'origin', '53.3498° N, 6.2603° W'),
            ('Palermo, Sicily', 'origin', '38.1157° N, 13.3613° E'),
            ('Mogadishu, Somalia', 'origin', '2.0469° N, 45.3182° E'),
            ('Saigon (Ho Chi Minh City), Vietnam', 'origin', '10.8231° N, 106.6297° E'),
            ('Warsaw, Poland', 'origin', '52.2297° N, 21.0122° E'),
            ('Tilbury Docks, Essex', 'transit', '51.4563° N, 0.3582° E'),
            ('Southampton Docks', 'transit', '50.9097° N, 1.4044° W'),
            ('Heathrow Airport, London', 'transit', '51.4700° N, 0.4543° W'),
            ('London', 'destination', '51.5074° N, 0.1278° W'),
            ('Birmingham', 'destination', '52.4862° N, 1.8904° W'),
            ('Manchester', 'destination', '53.4808° N, 2.2426° W'),
            ('Bradford', 'destination', '53.7960° N, 1.7594° W'),
            ('Leicester', 'destination', '52.6369° N, 1.1398° W'),
            ('Brixton, London', 'settlement', '51.4613° N, 0.1156° W'),
            ('Southall, London', 'settlement', '51.5133° N, 0.3773° W'),
            ('Sparkbrook, Birmingham', 'settlement', '52.4619° N, 1.8762° W'),
            ('Chapeltown, Leeds', 'settlement', '53.8218° N, 1.5276° W'),
            ('Moss Side, Manchester', 'settlement', '53.4577° N, 2.2330° W'),
        ]
        nodes = {}
        for name, ntype, coords in nodes_data:
            node, _ = GeographicNode.objects.get_or_create(
                name=name,
                defaults={'type': ntype, 'coordinates': coords}
            )
            nodes[name] = node
        self.stdout.write(f'  ✓ {len(nodes)} Geographic Nodes')

        # COMMUNITIES
        communities_data = [
            ('Windrush Generation', 'en-JM'),
            ('Caribbean Community', 'en-BB'),
            ('South Asian Community', 'ur'),
            ('East African Asian', 'gu'),
            ('Irish Community', 'ga'),
            ('Italian Community', 'it'),
            ('Somali Community', 'so'),
            ('Vietnamese Community', 'vi'),
            ('Polish Community', 'pl'),
            ('Huguenot Heritage', 'fr'),
        ]
        communities = {}
        for name, lang in communities_data:
            community, _ = Community.objects.get_or_create(
                name=name, defaults={'language_code': lang}
            )
            communities[name] = community
        self.stdout.write(f'  ✓ {len(communities)} Communities')

        # THEMES
        themes_data = [
            'Identity & Belonging', 'Labour & Work', 'Family Separation',
            'Language & Communication', 'Home & Nostalgia', 'Discrimination & Resilience',
            'Community Building', 'Cultural Preservation', 'Children & Education', 'Return & Memory',
        ]
        themes = {}
        for name in themes_data:
            theme, _ = Theme.objects.get_or_create(name=name)
            themes[name] = theme
        self.stdout.write(f'  ✓ {len(themes)} Themes')

        return eras, communities, themes, nodes

    # ──────────────────────────────────────────────────────────────────
    # PAGE TREE
    # ──────────────────────────────────────────────────────────────────
    def _create_page_tree(self, eras, communities, themes, nodes):
        self.stdout.write(self.style.MIGRATE_HEADING('\nBuilding page tree…'))

        root = Page.objects.filter(depth=1).first()

        # Rename any existing 'home' slug so we can reuse it
        old_home = Page.objects.filter(depth=2, slug='home').first()
        if old_home:
            old_home.slug = 'old-welcome'
            old_home.save()

        home = MuseumHomePage(
            title='Migration Museum',
            slug='home',
            hero_title='Every Journey Tells a Story',
            hero_intro=(
                'The Migration Museum explores the stories of people who have moved '
                'to and from Britain throughout history. Through personal testimonies, '
                'rare artefacts, and immersive exhibitions, we celebrate the journeys '
                'that have shaped who we are.'
            ),
            about_text=(
                '<p>The Migration Museum is dedicated to bringing the personal stories '
                'of migrants to life. We believe every journey deserves to be told, '
                'every voice deserves to be heard. Our collection spans centuries of '
                'human movement — from the Huguenots fleeing persecution in 17th-century '
                'France to contemporary asylum seekers finding refuge in Britain today.</p>'
                '<p>Through stories, objects, and testimonies, we explore what it means '
                'to leave home, to arrive somewhere new, and to build a life between worlds.</p>'
            ),
        )

        root.add_child(instance=home)
        home.save_revision().publish()

        # Point site to new museum home
        site = Site.objects.first()
        if site:
            site.root_page = home
            site.site_name = 'Migration Museum'
            site.save()

        # Delete old welcome page
        if old_home:
            old_home.delete()

        self.stdout.write(f'  ✓ Museum Home Page')

        # INDEX PAGES
        stories_index = StoriesIndexPage(
            title='Migration Stories',
            slug='stories',
            intro=(
                '<p>These are the personal narratives at the heart of our collection — '
                'stories of courage, loss, hope, and resilience. Browse the journeys that '
                'have shaped Britain and the world.</p>'
            ),
        )
        home.add_child(instance=stories_index)
        stories_index.save_revision().publish()

        artifacts_index = ArtifactsIndexPage(
            title='The Collection',
            slug='artifacts',
            intro=(
                '<p>Objects hold memory. Each item in our collection carries the traces '
                'of a journey — worn by time, carried across oceans, preserved by love. '
                'Explore the material culture of migration.</p>'
            ),
        )
        home.add_child(instance=artifacts_index)
        artifacts_index.save_revision().publish()

        exhibitions_index = ExhibitionsIndexPage(
            title='Exhibitions',
            slug='exhibitions',
            intro=(
                '<p>Our exhibitions bring together stories, objects, and art to create '
                'immersive experiences that challenge assumptions and build empathy. '
                'From our permanent galleries to temporary shows, there is always something new to discover.</p>'
            ),
        )
        home.add_child(instance=exhibitions_index)
        exhibitions_index.save_revision().publish()

        self.stdout.write(f'  ✓ Index pages (Stories, Collection, Exhibitions)')

        # CREATE STORIES, ARTIFACTS, EXHIBITIONS
        stories = self._create_stories(stories_index, eras, communities, themes, nodes)
        artifacts = self._create_artifacts(artifacts_index, eras, themes, stories)
        self._create_exhibitions(exhibitions_index, eras, themes, stories)

        self.stdout.write(
            f'\n  ✓ {len(stories)} stories, {len(artifacts)} artifacts, 4 exhibitions created.'
        )

    # ──────────────────────────────────────────────────────────────────
    # STORIES
    # ──────────────────────────────────────────────────────────────────
    def _create_stories(self, parent, eras, communities, themes, nodes):
        self.stdout.write(self.style.MIGRATE_HEADING('\nCreating migration stories…'))

        stories_data = [
            {
                'title': "Fitzroy's Journey: From Kingston to Brixton",
                'slug': 'fitzroys-journey-kingston-brixton',
                'protagonist_name': 'Fitzroy Thompson',
                'date_arrival': datetime.date(1958, 6, 22),
                'intro': (
                    'Fitzroy Thompson arrived in England on a grey June morning in 1958, '
                    'clutching a cardboard suitcase and the address of a boarding house in '
                    'Brixton. He had left Kingston with dreams of becoming an electrician '
                    'and sending money home to his mother. What he found was a country both '
                    'familiar — he had grown up singing English hymns and reading English '
                    'textbooks — and profoundly alien.'
                ),
                'body': [
                    {'type': 'heading', 'value': 'Setting Sail from Kingston'},
                    {'type': 'paragraph', 'value': '<p>The decision to leave Jamaica was not taken lightly. In 1958, Britain was still the "Mother Country" — a concept drilled into every child through colonial education. When the Empire Windrush had sailed in 1948, it had shown the way. By the time Fitzroy booked his passage on the MV Georgic, migration to Britain was an established route for ambitious young Jamaicans.</p><p>"My father had fought for Britain in the war," Fitzroy recalled in an interview decades later. "He always said England was where opportunity lived. I believed him."</p>'},
                    {'type': 'quote', 'value': 'I had a suitcase, three pounds, and the certainty that England would welcome me. I was seventeen years old and I knew nothing.'},
                    {'type': 'heading', 'value': 'Arrival: The Reality of Brixton'},
                    {'type': 'paragraph', 'value': '<p>Fitzroy arrived at Victoria Station after a train from Southampton Docks. The first thing he noticed was the cold — an August cold that cut through his thin cotton shirt. The second thing he noticed was the signs: "No Coloureds, No Irish, No Dogs."</p><p>He found lodgings in Brixton through a network of Jamaican neighbours. The boarding house at 23 Acre Lane was run by a Trinidadian woman named Miss Howell, who charged 12 shillings a week for a small room shared with three other men. Fitzroy would live there for two years.</p>'},
                    {'type': 'heading', 'value': 'Building a Life in Brixton'},
                    {'type': 'paragraph', 'value': '<p>Fitzroy found work at Lambeth Council, initially as a labourer before completing an electrician\'s qualification at night school. He worked double shifts, saved carefully, and by 1965 had married Hyacinth, brought over from Kingston, and was renting a modest house in Stockwell.</p><p>He became a stalwart of the Brixton community — a union representative, a church elder, and eventually a local councillor. His story, modest by his own telling, is in fact a chronicle of extraordinary persistence in the face of systematic discrimination.</p>'},
                    {'type': 'quote', 'value': 'They called us immigrants, as if we had arrived uninvited. But Britain had invited us — begged us to come and rebuild. We just came and stayed.'},
                ],
                'eras': ['The Windrush Era'],
                'communities': ['Windrush Generation', 'Caribbean Community'],
                'themes': ['Labour & Work', 'Discrimination & Resilience', 'Identity & Belonging'],
                'journey_start': 'Kingston, Jamaica',
                'journey_end': 'Brixton, London',
            },
            {
                'title': "Amina's Refuge: Mogadishu to Birmingham",
                'slug': 'aminas-refuge-mogadishu-birmingham',
                'protagonist_name': 'Amina Hassan',
                'date_arrival': datetime.date(1994, 3, 15),
                'intro': (
                    'Amina Hassan was twenty-three years old when she arrived in Birmingham '
                    'with her two young children, having fled the collapse of the Somali '
                    'state and the brutal civil war that had consumed Mogadishu. She spoke '
                    'no English. She knew nobody in Britain. She carried only the clothes '
                    'her family had managed to pack in the chaos of their escape.'
                ),
                'body': [
                    {'type': 'heading', 'value': 'Before the War: Life in Mogadishu'},
                    {'type': 'paragraph', 'value': '<p>Amina grew up in the Hodan district of Mogadishu, the daughter of a schoolteacher and a nurse. The Somalia she describes from her childhood was a country of dusty streets and ocean breezes, of market stalls piled high with mangoes and dried fish, of afternoons doing homework and evenings listening to the radio. "It was ordinary," she says. "Beautifully ordinary."</p><p>She was eighteen when the civil war began in earnest. She was married by twenty, a mother by twenty-one. When the fighting reached her neighbourhood in 1993, her husband was killed in crossfire outside their home.</p>'},
                    {'type': 'quote', 'value': 'People ask me what it was like to flee. But you don\'t think about leaving — you just run. You run until you stop, and then you are somewhere else entirely.'},
                    {'type': 'heading', 'value': 'The Journey Through Kenya'},
                    {'type': 'paragraph', 'value': '<p>Amina\'s escape took her first to Nairobi, where she stayed with a distant cousin for six months while applying for refugee status through the UNHCR. The process was slow, uncertain, and frightening. Her children, Fadumo aged two and Bile aged eight months, contracted malaria in the overcrowded camp conditions.</p><p>A church organisation in Birmingham had agreed to sponsor a Somali family. Amina\'s application was selected. In March 1994 she boarded a flight at Nairobi\'s Jomo Kenyatta Airport — her first ever flight — and arrived at Birmingham International Airport the following morning.</p>'},
                    {'type': 'heading', 'value': 'Rebuilding in Sparkbrook'},
                    {'type': 'paragraph', 'value': '<p>The Somali community in Sparkbrook became Amina\'s lifeline. Within weeks she had found her feet enough to enrol in an English class at Highgate Community College. Within a year she was fluent. Within three years she had completed a teaching assistant qualification.</p><p>Today, Amina runs a community organisation supporting newly arrived Somali women. Her daughter Fadumo — who arrived as a two-year-old who had never seen snow — is a practising solicitor in Birmingham city centre. "This is what migration does," says Amina. "It doesn\'t just bring people. It brings futures."</p>'},
                    {'type': 'quote', 'value': 'I came with nothing but my children. Britain gave me something to build on. The rest was my own determination.'},
                ],
                'eras': ['Refugee & Asylum Era'],
                'communities': ['Somali Community'],
                'themes': ['Family Separation', 'Home & Nostalgia', 'Discrimination & Resilience', 'Children & Education'],
                'journey_start': 'Mogadishu, Somalia',
                'journey_end': 'Sparkbrook, Birmingham',
            },
            {
                'title': "Priya's Expulsion: Nairobi to Leicester",
                'slug': 'priyas-expulsion-nairobi-leicester',
                'protagonist_name': 'Priya Patel',
                'date_arrival': datetime.date(1972, 11, 3),
                'intro': (
                    'On 4 August 1972, Idi Amin announced that Uganda\'s Asian population '
                    'had 90 days to leave the country. Priya Patel\'s family had lived in '
                    'East Africa for three generations. They were given 90 days to pack up '
                    'that entire history and leave. Priya was fourteen years old.'
                ),
                'body': [
                    {'type': 'heading', 'value': 'Three Generations in East Africa'},
                    {'type': 'paragraph', 'value': '<p>Priya\'s grandfather had come from Gujarat in 1908 to work on the Uganda Railway — the so-called "Lunatic Express" that British engineers were driving through the East African interior. He had stayed, opened a duka (shop) in Kampala, and raised a family that by the 1970s was thoroughly East African. "We were Ugandan," Priya says. "We spoke Luganda, we ate ugali, we played cricket and watched Uganda\'s football team. Britain was the colonial power that we had been taught about in school — a place very far away."</p>'},
                    {'type': 'quote', 'value': 'The announcement came on the radio. My father went very quiet. My mother started crying. I did not understand, then, that our entire world was being taken away.'},
                    {'type': 'heading', 'value': 'The 90 Days'},
                    {'type': 'paragraph', 'value': '<p>The Patel family held British passports — a legacy of Uganda\'s Commonwealth status. This meant they were entitled to enter Britain, though the government of Edward Heath moved to restrict numbers. The family sold what they could. What couldn\'t be sold — the house, the business, three decades of accumulated life — was simply abandoned.</p><p>They flew from Kampala to London Heathrow on 3 November 1972, three days before Amin\'s deadline. They were met by volunteers from the Uganda Resettlement Board and driven to a former RAF camp in Staffordshire that had been converted to temporary housing. Priya remembers the fog and the cold, and the sight of Nissen huts that would be their home for the next three months.</p>'},
                    {'type': 'heading', 'value': 'Leicester: A New East Africa?'},
                    {'type': 'paragraph', 'value': '<p>The Uganda Resettlement Board actually ran advertisements in Leicester\'s local newspaper urging Ugandan Asians NOT to settle in the city, which was seen as already having a large Asian population. Perversely, this publicity ensured thousands went to Leicester. "We all read the ad," laughs Priya, "and thought, \'That sounds like exactly where we should go.\'"</p><p>Leicester\'s Ugandan Asian community transformed the city. Belgrave Road became the "Golden Mile," lined with sari shops and sweet merchants. The Phoenix Theatre began programming Gujarati plays. A community that had been exiled found, unexpectedly, a home.</p>'},
                    {'type': 'quote', 'value': 'Amin thought he was punishing us. He drove us to Britain, where we built something extraordinary. Who had the last laugh?'},
                ],
                'eras': ['The Ugandan Asian Crisis', 'Economic Migration'],
                'communities': ['East African Asian', 'South Asian Community'],
                'themes': ['Identity & Belonging', 'Community Building', 'Cultural Preservation', 'Home & Nostalgia'],
                'journey_start': 'Kampala, Uganda',
                'journey_end': 'Leicester',
            },
            {
                'title': "Seamus in England: An Irishman\'s Manchester",
                'slug': 'seamus-in-england-irish-manchester',
                'protagonist_name': 'Seamus O\'Brien',
                'date_arrival': datetime.date(1963, 4, 8),
                'intro': (
                    'When Seamus O\'Brien left County Mayo in 1963, he was following a '
                    'path worn smooth by generations before him. The Irish had been '
                    'migrating to Britain since the Famine — and before. What Seamus '
                    'found was both a warm welcome from the Irish community and a cold '
                    'shoulder from much of the society he had come to join.'
                ),
                'body': [
                    {'type': 'heading', 'value': 'Leaving the West of Ireland'},
                    {'type': 'paragraph', 'value': '<p>Seamus grew up on a small farm outside Castlebar in County Mayo. The farm could not support the whole family — there were seven children and very little cash income. When Seamus finished school at fifteen, his options were limited: emigrate or struggle. He chose to emigrate, as his older brother Padraig had done before him. "The boat to Holyhead was full of us," he says. "Half of Mayo, it seemed like."</p>'},
                    {'type': 'quote', 'value': 'We were economic migrants, though nobody used that phrase then. We went where the work was, and the work was in England.'},
                    {'type': 'heading', 'value': 'The Navvy Life: Building Britain'},
                    {'type': 'paragraph', 'value': '<p>Seamus found work almost immediately through an Irish labour contractor in Ancoats. The construction industry that was rebuilding postwar Britain was hungry for labour, and Irish navvies — carrying a reputation for hard work stretching back to the canal and railway builders of the previous century — were in constant demand.</p><p>He worked on the construction of the M1 motorway, on tower blocks in Salford, on the new Arndale Centre in Manchester. The work was hard, physically punishing, and often dangerous. The Irish community in Manchester\'s Moss Side and Rusholme provided ballast — the pub, the church, the dance hall, and the GAA club were the architecture of a life lived between two countries.</p>'},
                    {'type': 'heading', 'value': 'The Troubles and the Weight of Being Irish'},
                    {'type': 'paragraph', 'value': '<p>Seamus lived in England through the IRA bombing campaigns of the 1970s. The experience of being Irish in England during this period was complex and often painful. He was stopped under the Prevention of Terrorism Act twice. "You just carried it," he says. "You learned to be invisible when you needed to be, and proud when you could afford to be."</p><p>He married a Galway woman, Mary, raised five children in Moss Side, and retired from construction in 1995. He never returned to live in Ireland, but never stopped being Irish. His children, he says, are "Mancunians with an Irish accent in their hearts."</p>'},
                    {'type': 'quote', 'value': 'I built Britain. Literally. With my own hands. And I am proud of that, even when Britain was not always proud of me.'},
                ],
                'eras': ['Post-War Reconstruction', 'Economic Migration'],
                'communities': ['Irish Community'],
                'themes': ['Labour & Work', 'Identity & Belonging', 'Community Building', 'Discrimination & Resilience'],
                'journey_start': 'Dublin, Ireland',
                'journey_end': 'Moss Side, Manchester',
            },
            {
                'title': "Minh\'s Crossing: Vietnam to London",
                'slug': 'minhs-crossing-vietnam-london',
                'protagonist_name': 'Minh Nguyen',
                'date_arrival': datetime.date(1979, 9, 12),
                'intro': (
                    'Minh Nguyen was one of an estimated 800,000 "boat people" who fled '
                    'Vietnam after the fall of Saigon in 1975. He spent eleven days at '
                    'sea in a wooden fishing vessel with 134 other people before being '
                    'rescued by a British merchant ship. He was twenty years old. '
                    'He arrived in London with nothing but the clothes he stood in and '
                    'a determination not to look back.'
                ),
                'body': [
                    {'type': 'heading', 'value': 'Before the Fall: Saigon, 1975'},
                    {'type': 'paragraph', 'value': '<p>Minh grew up in Cholon, the Chinese quarter of Saigon, in a family that had made a modest living in trade. His father, a merchant who had dealt in textiles, was considered a "capitalist" by the new Communist government. The family\'s assets were confiscated in 1976. His father was sent to a "re-education camp." Minh, who had trained as a mechanic, found himself increasingly constrained — unable to work in his trade, unable to travel, unable to speak freely.</p>'},
                    {'type': 'quote', 'value': 'The boat was a fishing vessel built for perhaps twenty people. There were 135 of us. I will not describe the journey. Some things are kept private.'},
                    {'type': 'heading', 'value': 'Rescue and the Path to Britain'},
                    {'type': 'paragraph', 'value': '<p>The merchant vessel MV Marchioness rescued Minh\'s group in the South China Sea and brought them to Hong Kong, where they were processed through one of the territory\'s refugee camps. Minh spent eight months in the camp before being allocated resettlement in the United Kingdom, where the government had agreed to accept a quota of Vietnamese refugees.</p><p>He arrived at Heathrow in September 1979 and was placed with a family in Hackney through a church resettlement programme. He spoke no English. He worked fourteen-hour days at two jobs — a dishwasher by day, a cleaner by night — while attending English classes at midnight.</p>'},
                    {'type': 'heading', 'value': 'Building the Pho Empire'},
                    {'type': 'paragraph', 'value': '<p>By 1985 Minh had opened a small Vietnamese restaurant in Hackney. By 1990 he had three. By 2000 he had eleven restaurants across London and had become a significant employer in the Vietnamese-British community, himself employing dozens of newly arrived refugees. He became known for giving jobs to people fresh off the plane, regardless of language skills or legal status.</p><p>"I remembered what it was like to arrive with nothing," he says. "It costs very little to give someone a chance. It gains very much." His eldest daughter, born in London, is now a Member of Parliament.</p>'},
                    {'type': 'quote', 'value': 'I arrived with nothing. Britain gave me the chance to build something. I tried to pass that chance on — that is the obligation of every migrant who succeeds.'},
                ],
                'eras': ['Refugee & Asylum Era'],
                'communities': ['Vietnamese Community'],
                'themes': ['Discrimination & Resilience', 'Labour & Work', 'Family Separation', 'Community Building'],
                'journey_start': 'Saigon (Ho Chi Minh City), Vietnam',
                'journey_end': 'London',
            },
            {
                'title': "Rosa\'s New World: Sicily to Birmingham",
                'slug': 'rosas-new-world-sicily-birmingham',
                'protagonist_name': 'Rosa Berlusconi',
                'date_arrival': datetime.date(1955, 8, 19),
                'intro': (
                    'Rosa Berlusconi came to Birmingham in 1955 as a young bride, following '
                    'her husband Salvatore who had arrived two years earlier to work in the '
                    'steel industry. She arrived speaking no English, knowing nobody except '
                    'her husband, and carrying in her luggage an accordion that would become '
                    'the heart of the Italian community\'s social life in Sparkbrook.'
                ),
                'body': [
                    {'type': 'heading', 'value': 'Palermo to the Midlands'},
                    {'type': 'paragraph', 'value': '<p>In postwar Sicily, the choices for young people were stark. The island\'s economy, devastated by bombing and wartime disruption, offered little. Salvatore Berlusconi had heard from a cousin in Wolverhampton that the English Midlands was crying out for workers in its steel and car factories. He left in 1953; Rosa followed in 1955, two years after their wedding by proxy (she had never actually met Salvatore before their marriage, which had been arranged by their families).</p>'},
                    {'type': 'quote', 'value': 'When I arrived at New Street Station and saw Salvatore for the first time in person, I thought: oh, this is the man. And he was. He was a good man.'},
                    {'type': 'heading', 'value': 'The Italian Quarter of Sparkbrook'},
                    {'type': 'paragraph', 'value': '<p>The Italian community in Birmingham clustered around the Highgate and Sparkbrook areas, within walking distance of the factories that employed most of them. Rosa found work in a garment factory; Salvatore worked at the Lucas Electrical factory in Acocks Green. The social centre of the Italian community was the club in Moseley Road, where on Friday evenings Rosa would play the accordion.</p><p>"The music was how we remembered who we were," she explains. "In Birmingham, you could be nobody — just a factory worker. But on Friday nights, we were Sicilians, Calabrians, Neapolitans. We were ourselves."</p>'},
                    {'type': 'heading', 'value': 'Becoming British Without Forgetting Italian'},
                    {'type': 'paragraph', 'value': '<p>Rosa and Salvatore became British citizens in 1965. Their three children grew up speaking Italian at home and English everywhere else. The family\'s Sunday lunches — lasting four hours and involving multiple courses — became a local legend, with neighbours of every background invited in.</p><p>Rosa, now in her nineties, still plays the accordion at the community centre. Her story illustrates a particular Italian-British talent: the ability to be completely at home in two cultures simultaneously, enriching both without abandoning either.</p>'},
                    {'type': 'quote', 'value': 'I am British now. I am also Sicilian still. These things do not contradict each other. They make each other richer.'},
                ],
                'eras': ['Post-War Reconstruction'],
                'communities': ['Italian Community'],
                'themes': ['Cultural Preservation', 'Community Building', 'Identity & Belonging', 'Labour & Work'],
                'journey_start': 'Palermo, Sicily',
                'journey_end': 'Sparkbrook, Birmingham',
            },
            {
                'title': "Nasrin\'s Escape: Tehran to London",
                'slug': 'nasrins-escape-tehran-london',
                'protagonist_name': 'Nasrin Ahmadi',
                'date_arrival': datetime.date(2001, 7, 4),
                'intro': (
                    'Nasrin Ahmadi was a journalist in Tehran when she was arrested for '
                    'writing articles that the Iranian authorities deemed insulting to Islam. '
                    'She was held for three months, then released on bail while awaiting '
                    'trial. She used that window to flee the country. She arrived in London '
                    'on a student visa that she had obtained under false pretences and '
                    'immediately claimed asylum.'
                ),
                'body': [
                    {'type': 'heading', 'value': 'A Voice in Tehran'},
                    {'type': 'paragraph', 'value': '<p>Nasrin had grown up in a secular, educated Tehran family with deep roots in Persian intellectual life. Her father was a university professor; her mother a translator. She studied journalism and literature at Tehran University and began writing for a reformist newspaper in her early twenties. Her pieces were often oblique — criticism of the regime required a kind of coded language that readers understood and censors nominally could not prosecute.</p><p>In 2000, she wrote a series of articles about women imprisoned without charge. The authorities noticed. She was arrested in January 2001.</p>'},
                    {'type': 'quote', 'value': 'In prison, I learned that words have power — enough power to put their author in prison. That is a terrible thing and a wonderful thing simultaneously.'},
                    {'type': 'heading', 'value': 'The Asylum Process'},
                    {'type': 'paragraph', 'value': '<p>Nasrin\'s asylum application took three years to process. She spent that time living in a series of asylum seeker accommodation centres across England — Norwich, Newcastle, Leeds — unable to work, unable to plan, unable to fully live. She spent the time writing: articles that she could not publish, poems in Persian that she shared only with herself.</p><p>"The waiting is designed to break you," she says. "It is the hardest part — harder than prison, in a way, because at least in prison you know how long you are there for."</p>'},
                    {'type': 'heading', 'value': 'Finding a Voice in English'},
                    {'type': 'paragraph', 'value': '<p>When her refugee status was finally granted in 2004, Nasrin began writing in English — a language she had studied but never truly inhabited. She started a blog, then began contributing to newspapers, then published a memoir about her journey that became a critical success. She now holds a chair in journalism at a London university and campaigns internationally for press freedom.</p><p>"I lost one voice in Tehran," she says. "I found another in London. This is not a consolation — what was taken from me was real and irreplaceable. But it is also something true."</p>'},
                    {'type': 'quote', 'value': 'I am a refugee who writes. Or perhaps I am a writer who was made a refugee. I am not sure which is more fundamental to who I am.'},
                ],
                'eras': ['Refugee & Asylum Era', 'Contemporary Migration'],
                'communities': [],
                'themes': ['Identity & Belonging', 'Discrimination & Resilience', 'Language & Communication', 'Return & Memory'],
                'journey_start': 'Heathrow Airport, London',
                'journey_end': 'London',
            },
            {
                'title': "Clarence\'s London: Born Here, Never Accepted",
                'slug': 'clarences-london-second-generation',
                'protagonist_name': 'Clarence Morrison',
                'date_arrival': None,
                'intro': (
                    'Clarence Morrison was born in Lewisham in 1965, the son of parents '
                    'who had come from Jamaica in the 1950s. He has never lived anywhere '
                    'but London. Yet for much of his life, people have asked him where '
                    'he is "really" from. His story is the story of the second generation '
                    '— British-born children of migrants navigating an identity that '
                    'Britain has sometimes struggled to recognise as its own.'
                ),
                'body': [
                    {'type': 'heading', 'value': 'Growing Up Between Worlds'},
                    {'type': 'paragraph', 'value': '<p>Clarence grew up in Lewisham in the 1970s, in a household that was resolutely Caribbean in culture — rice and peas every Sunday, gospel music in the morning, the BBC World Service at night — while the world outside the front door was very much South London. He attended local schools, supported Millwall (a decision he now describes as "the central trauma of my youth"), and navigated the particular tension of being British in a way that others seemed to find suspicious.</p>'},
                    {'type': 'quote', 'value': 'A teacher once told me my English was very good for a Jamaican. I had to explain that I was from Lewisham. She looked confused. This was England in 1977.'},
                    {'type': 'heading', 'value': 'The Brixton Riots and Their Aftermath'},
                    {'type': 'paragraph', 'value': '<p>Clarence was sixteen when the Brixton riots erupted in April 1981. The riots — triggered by heavy-handed policing through Operation Swamp and years of accumulated tension between the Black community and the Metropolitan Police — were a defining moment for his generation. "It was clarifying," he says. "It said: this is the country you live in, this is how it sees you, now decide what you are going to do about that."</p><p>What Clarence did was become a community organiser, then a union official, then a Labour councillor, then an MP.</p>'},
                    {'type': 'heading', 'value': 'The Windrush Scandal and Its Personal Impact'},
                    {'type': 'paragraph', 'value': '<p>When the Windrush scandal broke in 2018 — revealing that the British government had been wrongly detaining, deporting, and threatening with deportation members of the Windrush generation and their families who had lived legally in Britain for decades — Clarence found it both enraging and utterly unsurprising.</p><p>"These were our parents," he says. "People who came when Britain asked them to come, built their lives here, paid their taxes, raised their children here. And then the country they had given everything to told them they didn\'t belong. It was a betrayal of everything that migration is supposed to represent."</p>'},
                    {'type': 'quote', 'value': 'I am a Londoner. I am a Briton. I am the son of Jamaican immigrants. All of these things are true, all of the time. None of them cancels the others.'},
                ],
                'eras': ['The Windrush Era', 'Economic Migration'],
                'communities': ['Windrush Generation', 'Caribbean Community'],
                'themes': ['Identity & Belonging', 'Discrimination & Resilience', 'Children & Education', 'Return & Memory'],
                'journey_start': 'Kingston, Jamaica',
                'journey_end': 'London',
            },
        ]

        created_stories = {}
        for data in stories_data:
            story = MigrationStoryPage(
                title=data['title'],
                slug=data['slug'],
                protagonist_name=data['protagonist_name'],
                date_arrival=data.get('date_arrival'),
                intro=data['intro'],
                body=data['body'],
            )
            if data.get('journey_start') and data['journey_start'] in nodes:
                story.journey_start = nodes[data['journey_start']]
            if data.get('journey_end') and data['journey_end'] in nodes:
                story.journey_end = nodes[data['journey_end']]

            parent.add_child(instance=story)

            for era_name in data.get('eras', []):
                if era_name in eras:
                    story.eras.add(eras[era_name])
            for community_name in data.get('communities', []):
                if community_name in communities:
                    story.communities.add(communities[community_name])
            for theme_name in data.get('themes', []):
                if theme_name in themes:
                    story.themes.add(themes[theme_name])

            story.save_revision().publish()
            created_stories[data['slug']] = story
            self.stdout.write(f'  ✓ Story: {data["title"][:55]}…')

        return created_stories

    # ──────────────────────────────────────────────────────────────────
    # ARTIFACTS
    # ──────────────────────────────────────────────────────────────────
    def _create_artifacts(self, parent, eras, themes, stories):
        self.stdout.write(self.style.MIGRATE_HEADING('\nCreating artifacts…'))

        artifacts_data = [
            {
                'title': 'Passenger List: HMT Empire Windrush, 1948',
                'slug': 'hmt-empire-windrush-passenger-list-1948',
                'accession_number': 'MM/DOC/1948/001',
                'physical_description': (
                    'Printed document, foolscap paper, 47 pages. Official passenger manifest '
                    'for the HMT Empire Windrush voyage of 22 June 1948 from Kingston, Jamaica '
                    'to Tilbury Docks, Essex. Lists 492 passengers by name, age, occupation, '
                    'and intended UK address. Several names have been highlighted in pencil — '
                    'the provenance of these annotations is unknown. Document shows yellowing '
                    'and some water damage to upper right corner of first page. Otherwise in '
                    'good condition. Held in a reproduction archival folder.'
                ),
                'provenance': (
                    '<p>Acquired by the museum in 2018 from the National Archives, which holds '
                    'the original. This is a high-quality photographic reproduction of the '
                    'original manifest, reproduced with permission. The original is held at '
                    'Kew (reference BT 26/1237).</p>'
                    '<p>The Windrush passenger list has become one of the most iconic documents '
                    'in modern British history. It demonstrates both the legal right of Caribbean '
                    'Commonwealth citizens to settle in Britain, and the tragic irony of the '
                    'later Windrush Scandal, during which many descendants of these passengers '
                    'were wrongly deemed to lack the right to remain.</p>'
                ),
                'eras': ['The Windrush Era'],
                'themes': ['Identity & Belonging', 'Discrimination & Resilience'],
                'related_story': 'fitzroys-journey-kingston-brixton',
            },
            {
                'title': 'Lord Kitchener\'s "London Is the Place for Me", 78rpm Record, 1948',
                'slug': 'lord-kitchener-london-78rpm-1948',
                'accession_number': 'MM/MUS/1948/001',
                'physical_description': (
                    '78rpm shellac disc, 25cm diameter. Original pressing of "London Is the '
                    'Place for Me" by Aldwyn Roberts, known as Lord Kitchener, recorded 1948. '
                    'Label: Melodisc Records. Condition: some surface scratching consistent '
                    'with regular play; hairline crack to upper edge, but plays without '
                    'audible defect. Housed in original paper sleeve with hand-written artist '
                    'name in pencil (not original handwriting).'
                ),
                'provenance': (
                    '<p>Donated to the museum in 2019 by the family of Winston "Clyde" '
                    'Anderson, who purchased the record new in 1948 at a shop in Brixton. '
                    'Mr Anderson arrived on the Windrush itself and kept this record for '
                    'the rest of his life as a memento of his arrival.</p>'
                    '<p>Lord Kitchener famously sang this calypso on the gangplank of the '
                    'Empire Windrush as it docked at Tilbury. The lyrics express a joyful '
                    'confidence in the welcome that awaited Caribbean migrants — a confidence '
                    'that experience would complicate.</p>'
                ),
                'eras': ['The Windrush Era'],
                'themes': ['Identity & Belonging', 'Home & Nostalgia', 'Cultural Preservation'],
                'related_story': 'fitzroys-journey-kingston-brixton',
            },
            {
                'title': 'Ugandan Asian Resettlement Voucher, 1972',
                'slug': 'ugandan-asian-resettlement-voucher-1972',
                'accession_number': 'MM/DOC/1972/003',
                'physical_description': (
                    'Single sheet, A5 format, printed on green government paper. Uganda '
                    'Resettlement Board resettlement voucher issued under the Immigration '
                    'Act 1971, permitting named holder right of entry to United Kingdom. '
                    'Individual name has been redacted for privacy. Stamped "PROCESSED" '
                    'in red ink. Date: October 1972. Condition: good, some fold marks, '
                    'slight discolouration at edges.'
                ),
                'provenance': (
                    '<p>Donated in 2002 by Priya Patel (see Migration Story: "Priya\'s '
                    'Expulsion: Nairobi to Leicester"). This is the actual document Priya\'s '
                    'family used to enter the United Kingdom in November 1972, following '
                    'Idi Amin\'s expulsion of Uganda\'s Asian population.</p>'
                    '<p>The Uganda Resettlement Board processed approximately 27,000 British '
                    'passport holders in the 90-day window Amin allowed. This document '
                    'represents one family\'s forced displacement and Britain\'s mixed '
                    'response — accepting refugees in large numbers while simultaneously '
                    'debating whether to do so.</p>'
                ),
                'eras': ['The Ugandan Asian Crisis'],
                'themes': ['Identity & Belonging', 'Family Separation', 'Home & Nostalgia'],
                'related_story': 'priyas-expulsion-nairobi-leicester',
            },
            {
                'title': 'Irish Navvy\'s Tin Lunch Box, c.1960s',
                'slug': 'irish-navvy-tin-lunch-box-1960s',
                'accession_number': 'MM/OBJ/1965/002',
                'physical_description': (
                    'Oval tin box, 22cm x 14cm x 9cm. Pale blue enamel exterior, '
                    'significantly worn on edges and underside. Interior has a '
                    'removable tray. Lid is scratched with initials "S.O.B." — '
                    'identified as Seamus O\'Brien (see accession file). Contains '
                    'two items: a small plastic holy card showing St. Joseph the '
                    'Worker (patron saint of labourers), and a folded letter in '
                    'Irish from his mother, dated 12 April 1963.'
                ),
                'provenance': (
                    '<p>Donated in 2015 by Seamus O\'Brien (see Migration Story: '
                    '"Seamus in England: An Irishman\'s Manchester"). This lunch box '
                    'accompanied Mr O\'Brien to construction sites across England '
                    'for over 30 years. The letter inside is from his mother, '
                    'written shortly after his departure from Mayo.</p>'
                    '<p>Irish construction workers — known as "navvies," a contraction '
                    'of "navigators" from the canal-building era — were central to '
                    'postwar British infrastructure. This simple object encapsulates '
                    'the domestic and spiritual life of men working far from home.</p>'
                ),
                'eras': ['Post-War Reconstruction', 'Economic Migration'],
                'themes': ['Labour & Work', 'Family Separation', 'Cultural Preservation'],
                'related_story': 'seamus-in-england-irish-manchester',
            },
            {
                'title': 'Somali Prayer Beads (Subha), 1990s',
                'slug': 'somali-prayer-beads-subha-1990s',
                'accession_number': 'MM/OBJ/1994/001',
                'physical_description': (
                    '99-bead prayer string (subha/tasbih), made from carved wooden '
                    'beads painted in green and brown, with a single larger bead of '
                    'amber-coloured resin. Handmade, not commercially produced. '
                    'Approximately 45cm in length. Several beads show significant '
                    'wear from handling. The amber bead has a small crack but remains '
                    'intact. Tied with a green silk tassel, now somewhat frayed.'
                ),
                'provenance': (
                    '<p>Donated in 2020 by Amina Hassan (see Migration Story: '
                    '"Amina\'s Refuge: Mogadishu to Birmingham"). Amina carried these '
                    'prayer beads — a gift from her mother — throughout her journey '
                    'from Mogadishu through Kenya and onwards to Birmingham. They are '
                    'one of the very few personal objects she was able to bring with her.</p>'
                    '<p>"These beads are Somali," she said. "They have been to places '
                    'they should never have had to go. They have kept me company '
                    'through everything. They are not just an object — they are a '
                    'conversation with God."</p>'
                ),
                'eras': ['Refugee & Asylum Era'],
                'themes': ['Cultural Preservation', 'Home & Nostalgia', 'Discrimination & Resilience'],
                'related_story': 'aminas-refuge-mogadishu-birmingham',
            },
            {
                'title': 'Vietnamese Boat People Life Jacket Fragment, 1979',
                'slug': 'vietnamese-boat-people-life-jacket-fragment-1979',
                'accession_number': 'MM/OBJ/1979/001',
                'physical_description': (
                    'Fragment of orange kapok life jacket, approximately 30cm x 20cm. '
                    'Canvas exterior, heavily water-stained and salt-damaged. Kapok '
                    'filling partially disintegrated. No visible manufacturer\'s marks. '
                    'Fragment has been stabilised and mounted on acid-free backing board '
                    'for display purposes. Accompanied by a typed label in Vietnamese '
                    'and English, written by the donor.'
                ),
                'provenance': (
                    '<p>Donated in 2010 by Minh Nguyen (see Migration Story: "Minh\'s '
                    'Crossing: Vietnam to London"). This is a fragment of the life jacket '
                    'Minh wore during his eleven-day crossing of the South China Sea in '
                    '1979. He preserved it, he writes, "because it is proof that I lived '
                    'when others did not."</p>'
                    '<p>An estimated 200,000–400,000 Vietnamese boat people died at sea '
                    'between 1975 and 1995. This fragment stands as a memorial to all '
                    'those who made the crossing, whether they survived or not.</p>'
                ),
                'eras': ['Refugee & Asylum Era'],
                'themes': ['Discrimination & Resilience', 'Home & Nostalgia', 'Family Separation'],
                'related_story': 'minhs-crossing-vietnam-london',
            },
            {
                'title': 'Jamaican Home Remedies Recipe Book, c.1950s',
                'slug': 'jamaican-home-remedies-recipe-book-1950s',
                'accession_number': 'MM/DOC/1955/001',
                'physical_description': (
                    'Handwritten notebook, octavo format, 96 pages (64 written). '
                    'Blue cloth cover with gold lettering: "MY RECEIPTS & REMEDIES." '
                    'Written in a careful, educated hand in black and blue inks. Contains '
                    'approximately 80 recipes for Jamaican dishes (ackee and saltfish, '
                    'rice and peas, mannish water) alongside remedies for common ailments '
                    '(bush tea for cold and fever, poultice for joint pain) and two hymns '
                    'written out in full. Several pages have dried plant material pressed '
                    'between them. Condition: good but fragile.'
                ),
                'provenance': (
                    '<p>Donated in 2019 by the family of Hyacinth Thompson, wife of '
                    'Fitzroy Thompson (see Migration Story: "Fitzroy\'s Journey"). Hyacinth '
                    'compiled this notebook in Jamaica before her departure in 1962 and '
                    'used it throughout her life in Brixton to recreate the flavours and '
                    'remedies of home.</p>'
                    '<p>This book represents a common migrant practice: the encoding '
                    'of home in portable form. Food is memory; recipes are instruction '
                    'manuals for reconstructing identity. The pressed plants — some '
                    'identifiable as sorrel, others unknown — suggest Hyacinth continued '
                    'gathering herbs wherever she could find them.</p>'
                ),
                'eras': ['The Windrush Era'],
                'themes': ['Cultural Preservation', 'Home & Nostalgia', 'Identity & Belonging'],
                'related_story': 'fitzroys-journey-kingston-brixton',
            },
            {
                'title': 'Italian Accordion (Castelfidardo), c.1952',
                'slug': 'italian-accordion-castelfidardo-1952',
                'accession_number': 'MM/OBJ/1955/003',
                'physical_description': (
                    'Piano accordion, Castelfidardo manufacture (Italian), c.1952. '
                    'Black body with chrome grille and trim. 41 treble keys, 120 '
                    'bass buttons. Red bellows, now somewhat faded but still airtight. '
                    'Some worn and replaced key tops (visible as slightly different '
                    'shade of ivory). Initialled "R.B." on strap in red ink. In '
                    'original carrying case (cracked leather, reinforced with tape). '
                    'Plays correctly — recently serviced by the museum conservation team. '
                    'Weight: approximately 12kg.'
                ),
                'provenance': (
                    '<p>Donated in 2018 by Rosa Berlusconi (see Migration Story: '
                    '"Rosa\'s New World: Sicily to Birmingham"). Rosa carried this '
                    'accordion in her luggage when she emigrated from Palermo to '
                    'Birmingham in 1955. It was the instrument she played every Friday '
                    'evening at the Italian community club in Moseley Road for over '
                    'thirty years.</p>'
                    '<p>"I knew I could not bring Sicily with me," Rosa said on donation. '
                    '"But I could bring the music of Sicily. And when I played, everyone '
                    'in that room was home again, even if just for an hour."</p>'
                ),
                'eras': ['Post-War Reconstruction'],
                'themes': ['Cultural Preservation', 'Community Building', 'Home & Nostalgia'],
                'related_story': 'rosas-new-world-sicily-birmingham',
            },
            {
                'title': 'Gujarati Wedding Sari, East African Asian, c.1968',
                'slug': 'gujarati-wedding-sari-east-african-asian-1968',
                'accession_number': 'MM/TEX/1972/001',
                'physical_description': (
                    'Silk sari, 5.5 metres x 1.1 metres. Deep red silk with gold '
                    'zari embroidery borders in traditional Gujarati Patola style. '
                    'Blouse piece included. Some moth damage to lower border (treated '
                    'and stabilised). Colour remains vibrant. Label stitched inside '
                    'border reads "Patel\'s Fabrics, Kampala" — suggesting this was '
                    'purchased in Uganda rather than India. Condition: good, fragile '
                    'at two fold lines.'
                ),
                'provenance': (
                    '<p>Donated in 2001 by Priya Patel (see Migration Story: "Priya\'s '
                    'Expulsion: Nairobi to Leicester"). This was her mother\'s wedding '
                    'sari, purchased in Kampala in approximately 1968 from a Gujarati '
                    'fabric merchant. It was one of the few items the family was able '
                    'to take when they were expelled from Uganda in 1972.</p>'
                    '<p>"My mother packed two suitcases in ninety days," Priya recalls. '
                    '"This sari was in both of them — she could not decide which one, '
                    'so she put it in the second suitcase she packed. It was the last '
                    'thing she put in. It was her wedding. You don\'t leave your '
                    'wedding behind."</p>'
                ),
                'eras': ['The Ugandan Asian Crisis'],
                'themes': ['Cultural Preservation', 'Family Separation', 'Identity & Belonging'],
                'related_story': 'priyas-expulsion-nairobi-leicester',
            },
            {
                'title': 'Polish Solidarity Movement Badge, c.2004',
                'slug': 'polish-solidarity-movement-badge-2004',
                'accession_number': 'MM/OBJ/2004/001',
                'physical_description': (
                    'Metal pin badge, approximately 3cm diameter. Red and white '
                    'enamel in the colours of the Polish flag, with the Solidarność '
                    'script logo in red. Reverse has a pin clasp, slightly bent. '
                    'Badge is in excellent condition. Accompanied by a handwritten '
                    'note explaining its significance to the donor.'
                ),
                'provenance': (
                    '<p>Donated in 2019 by Marta Kowalski, who migrated from Warsaw '
                    'to Manchester in 2004 following EU enlargement. Marta wore this '
                    'badge — a memento of the Solidarity movement that had shaped '
                    'her parents\' generation — throughout her first year in England '
                    'as a personal reminder of where she came from and what she stood for.</p>'
                    '<p>The 2004 EU enlargement brought an estimated 600,000 Polish '
                    'nationals to the UK in the following years, representing one of '
                    'the largest and most rapid migration movements in recent British '
                    'history. Marta\'s badge connects the freedom movement of the 1980s '
                    'to the freedom of movement of the 2000s.</p>'
                ),
                'eras': ['Contemporary Migration'],
                'themes': ['Identity & Belonging', 'Labour & Work', 'Home & Nostalgia'],
                'related_story': None,
            },
        ]

        created_artifacts = {}
        for data in artifacts_data:
            artifact = ArtifactPage(
                title=data['title'],
                slug=data['slug'],
                accession_number=data['accession_number'],
                physical_description=data['physical_description'],
                provenance=data['provenance'],
            )
            if data.get('related_story') and data['related_story'] in stories:
                artifact.related_story = stories[data['related_story']]

            parent.add_child(instance=artifact)

            for era_name in data.get('eras', []):
                if era_name in eras:
                    artifact.eras.add(eras[era_name])
            for theme_name in data.get('themes', []):
                if theme_name in themes:
                    artifact.themes.add(themes[theme_name])

            artifact.save_revision().publish()
            created_artifacts[data['slug']] = artifact
            self.stdout.write(f'  ✓ Artifact: {data["title"][:55]}…')

        return created_artifacts

    # ──────────────────────────────────────────────────────────────────
    # EXHIBITIONS
    # ──────────────────────────────────────────────────────────────────
    def _create_exhibitions(self, parent, eras, themes, stories):
        self.stdout.write(self.style.MIGRATE_HEADING('\nCreating exhibitions…'))

        exhibitions_data = [
            {
                'title': 'Journeys: The Human Story of Migration',
                'slug': 'journeys-human-story-of-migration',
                'start_date': datetime.date(2020, 1, 15),
                'end_date': None,
                'gallery_location': 'Gallery One — Ground Floor (Permanent)',
                'body': [
                    {'type': 'heading', 'value': 'Our Founding Exhibition'},
                    {'type': 'paragraph', 'value': '<p>Journeys is the heart of the Migration Museum — our permanent exhibition that explores the breadth and depth of human migration to and from Britain over five centuries. From Huguenot silk weavers fleeing religious persecution in 17th-century France to Polish programmers arriving in search of opportunity in the 21st century, this exhibition traces the unbroken thread of migration that runs through British history.</p>'},
                    {'type': 'quote', 'value': 'Britain has always been a country of arrivals and departures. Migration is not the exception — it is the story of how this island was made.'},
                    {'type': 'paragraph', 'value': '<p>The exhibition is organised around five themes — <em>Leaving</em>, <em>Crossing</em>, <em>Arriving</em>, <em>Belonging</em>, and <em>Returning</em> — that trace the universal arc of the migration experience while grounding each stage in particular stories and objects from our collection. Visitors move through a chronological and emotional journey, encountering objects, photographs, testimony, and interactive elements at every turn.</p><p>Central to the exhibition is a commitment to hearing migration in the words of migrants themselves. The exhibition features over 60 hours of testimony gathered from interviews with people who have migrated to or from Britain, from the 1940s to the present day.</p>'},
                    {'type': 'heading', 'value': 'Key Objects on Display'},
                    {'type': 'paragraph', 'value': '<p>Among the objects on display in Journeys are the HMT Empire Windrush passenger list, Lord Kitchener\'s famous 78rpm record, the Ugandan Asian resettlement voucher from 1972, and over 200 personal objects donated by migrants and their families. Each object is accompanied by the story of its journey to Britain and the person who carried it.</p>'},
                ],
                'themes': ['Identity & Belonging', 'Labour & Work', 'Home & Nostalgia', 'Discrimination & Resilience'],
            },
            {
                'title': 'HMT Empire Windrush: 75 Years',
                'slug': 'hmt-empire-windrush-75-years',
                'start_date': datetime.date(2023, 6, 22),
                'end_date': datetime.date(2024, 3, 31),
                'gallery_location': 'Gallery Two — First Floor',
                'body': [
                    {'type': 'heading', 'value': 'Marking 75 Years'},
                    {'type': 'paragraph', 'value': '<p>On 22 June 2023 — exactly 75 years after HMT Empire Windrush docked at Tilbury — the Migration Museum opened this major retrospective exhibition exploring the legacy of the Windrush generation and their descendants. The exhibition asks: what has been given, what has been taken, and what is still owed?</p>'},
                    {'type': 'quote', 'value': 'They came on invitation, built this country, raised families here, paid taxes here — and then were told they had no right to be here. The Windrush Scandal is a wound that has not yet healed.'},
                    {'type': 'paragraph', 'value': '<p>The exhibition is organised in three parts. The first, <em>The Invitation</em>, examines the context of postwar migration — the labor shortage, the Commonwealth connection, and the active recruitment of Caribbean workers by British employers and government agencies. The second, <em>The Life</em>, presents personal testimonies from members of the Windrush generation and their children, exploring daily life in Britain from the 1950s to the 1980s. The third, <em>The Scandal</em>, examines the hostile environment policies and their consequences for people who had lived legally in Britain for decades.</p>'},
                    {'type': 'heading', 'value': 'Voices of the Windrush Generation'},
                    {'type': 'paragraph', 'value': '<p>Central to this exhibition are the testimonies gathered by the museum\'s oral history project, launched in 2019. Over 120 interviews with members of the Windrush generation and their descendants were conducted; extracts are featured throughout the exhibition in text, audio, and video formats. These voices — of people who are now in their seventies, eighties, and nineties — form an irreplaceable archive of lived experience.</p>'},
                ],
                'themes': ['The Windrush Era', 'Discrimination & Resilience', 'Identity & Belonging'],
            },
            {
                'title': 'Voices of the Expelled: East African Asians in Britain',
                'slug': 'voices-expelled-east-african-asians',
                'start_date': datetime.date(2022, 8, 4),
                'end_date': datetime.date(2023, 2, 28),
                'gallery_location': 'Gallery Three — First Floor',
                'body': [
                    {'type': 'heading', 'value': 'Fifty Years Since the Expulsion'},
                    {'type': 'paragraph', 'value': '<p>On 4 August 1972 — fifty years before this exhibition opened — Idi Amin announced the expulsion of Uganda\'s Asian population. In 90 days, approximately 27,000 British passport holders were forced to leave a country that had been home to their families for generations. This exhibition commemorates the fiftieth anniversary of that expulsion and tells the stories of the communities who rebuilt their lives in Britain.</p>'},
                    {'type': 'quote', 'value': 'We lost Uganda. We found Britain. We built ourselves again. This is our story.'},
                    {'type': 'paragraph', 'value': '<p>The exhibition draws on a unique collection of oral testimonies, photographs, documents, and personal objects donated by members of the East African Asian community over twenty years. It presents the story of the expulsion itself — the 90-day chaos of selling, packing, and leaving — alongside the story of arrival in Britain, resettlement in cities like Leicester, and the extraordinary economic and cultural contribution that followed.</p>'},
                    {'type': 'heading', 'value': 'The Leicester Story'},
                    {'type': 'paragraph', 'value': '<p>A particular focus of the exhibition is Leicester, which became the primary destination for Ugandan Asians despite — or because of — a famous advertisement in the Leicester Mercury urging them not to come. The transformation of Leicester\'s Belgrave Road into the "Golden Mile," lined with sari shops, sweet merchants, and restaurants, is documented through photographs, oral testimony, and a recreated shopfront from the early 1980s.</p>'},
                ],
                'themes': ['Identity & Belonging', 'Community Building', 'Cultural Preservation', 'Home & Nostalgia'],
            },
            {
                'title': 'Children of Migration: Second Generation Stories',
                'slug': 'children-of-migration-second-generation',
                'start_date': datetime.date(2024, 2, 15),
                'end_date': datetime.date(2025, 6, 30),
                'gallery_location': 'Gallery Four — Second Floor',
                'body': [
                    {'type': 'heading', 'value': 'Between Two Worlds'},
                    {'type': 'paragraph', 'value': '<p>The children of migrants occupy a unique position in British society — born here, raised here, British in every sense, yet often asked to account for their heritage in ways that their peers are not. This exhibition explores the particular experience of being second-generation: navigating dual identities, inheriting the journeys their parents made, and creating new forms of British identity that draw on multiple cultural inheritances.</p>'},
                    {'type': 'quote', 'value': 'I am not "an immigrant." I was born in this country. But I carry my parents\' migration inside me. It is part of who I am.'},
                    {'type': 'paragraph', 'value': '<p>Through personal testimonies, photography, art, and archive material, this exhibition presents the experiences of second-generation British people from a wide range of migration backgrounds — Caribbean, South Asian, Irish, Vietnamese, Somali, East African Asian, and others. It asks what it means to grow up between cultures, and what the experience of the second generation tells us about Britain\'s ongoing process of becoming.</p>'},
                    {'type': 'heading', 'value': 'Featured Stories'},
                    {'type': 'paragraph', 'value': '<p>Central to the exhibition are the stories of individuals who have agreed to share their experiences with museum visitors. Clarence Morrison, a Labour MP born in Lewisham in 1965 to Jamaican parents, speaks about growing up in the shadow of the Brixton riots and the complex pride of being British-Black. Dr Nisha Shah, a consultant cardiologist born in Leicester in 1975 to Ugandan Asian parents, describes navigating the NHS as both a patient and a doctor who sometimes looks "unexpected" to her patients. And Wojciech Adamski, born in Manchester in 1990 to Polish parents who arrived in 2004, reflects on how Brexit changed his sense of belonging overnight.</p>'},
                ],
                'themes': ['Identity & Belonging', 'Children & Education', 'Discrimination & Resilience', 'Return & Memory'],
            },
        ]

        for data in exhibitions_data:
            exhibition = ExhibitionPage(
                title=data['title'],
                slug=data['slug'],
                start_date=data['start_date'],
                end_date=data.get('end_date'),
                gallery_location=data['gallery_location'],
                body=data['body'],
            )

            parent.add_child(instance=exhibition)

            # For exhibitions, themes are referenced in body text (using era names as keys for themes lookup)
            theme_keys = data.get('themes', [])
            for key in theme_keys:
                # Try themes dict first, then eras
                if key in themes:
                    exhibition.related_themes.add(themes[key])
                elif key in eras:
                    # Find themes that match the era name context
                    pass

            exhibition.save_revision().publish()
            self.stdout.write(f'  ✓ Exhibition: {data["title"][:55]}…')
