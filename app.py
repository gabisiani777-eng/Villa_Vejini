import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path
from urllib.parse import quote
from datetime import date
import calendar
import uuid

from supabase import create_client


# ==================================================
# PAGE SETTINGS
# ==================================================

st.set_page_config(
    page_title="Villa Vejini",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BUCKET = "vejini-photos"

params = st.query_params
page = params.get("page", "home")
lang = params.get("lang", "EN")

if page not in ["home", "villa", "cottage", "admin"]:
    page = "home"

if lang not in ["GE", "EN"]:
    lang = "EN"


def navigate(new_page):
    st.query_params["page"] = new_page
    st.query_params["lang"] = lang
    st.rerun()


def change_language(new_lang):
    st.query_params["page"] = page
    st.query_params["lang"] = new_lang
    st.rerun()


# ==================================================
# SUPABASE CONNECTION
# ==================================================

@st.cache_resource
def get_supabase():
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["service_role_key"]
    return create_client(url, key)


try:
    supabase = get_supabase()
    SUPABASE_READY = True
    SUPABASE_ERROR = None
except Exception as error:
    supabase = None
    SUPABASE_READY = False
    SUPABASE_ERROR = str(error)


# ==================================================
# TRANSLATIONS
# ==================================================

TEXT = {
    "GE": {
        "subtitle": "სიმშვიდე, ბუნება და დაუვიწყარი დასვენება",
        "villa": "ვილა",
        "cottage": "ხის კოტეჯი",
        "villa_desc": "კომფორტული დასვენება ოჯახისა და მეგობრებისთვის",
        "cottage_desc": "მყუდრო გარემო წყვილებისთვის",
        "gallery": "ფოტო გალერეა",
        "faq": "ხშირად დასმული კითხვები",
        "reservation": "დაჯავშნა",
        "reservation_text": "დაგვიკავშირდით ან დაჯავშნეთ თქვენთვის სასურველი პლატფორმით.",
        "location": "ჩვენი მდებარეობა",
        "whatsapp": "WhatsApp-ით დაჯავშნა",
        "booking": "Booking.com-ზე დაჯავშნა",
        "airbnb": "Airbnb-ზე დაჯავშნა",
        "home": "მთავარი გვერდი",
        "choose_question": "აირჩიეთ კითხვა:",
        "explore_villa": "ვილას ნახვა",
        "explore_cottage": "კოტეჯის ნახვა",
        "admin": "ადმინისტრატორი",
        "login": "შესვლა",
        "logout": "გასვლა",
        "password": "პაროლი",
        "upload": "ატვირთვა",
        "delete": "წაშლა",
        "blocked": "დაკავებული დღეები",
        "select_date": "აირჩიეთ თარიღი",
        "block": "დღის დაკავება",
        "unblock": "დღის გათავისუფლება",
        "upload_hint": "აირჩიეთ ფოტო ასატვირთად",
        "no_photos": "ფოტოები ჯერ არ არის ატვირთული.",
        "admin_panel": "მართვის პანელი",
        "villa_calendar": "ვილას კალენდარი",
        "cottage_calendar": "კოტეჯის კალენდარი",
        "wrong_password": "პაროლი არასწორია.",
        "supabase_missing": "Supabase-თან კავშირი ვერ დამყარდა. შეამოწმეთ Secrets.",
        "month": "თვე",
        "year": "წელი",
        "available": "თავისუფალი",
        "unavailable": "დაკავებული"
    },

    "EN": {
        "subtitle": "Peace, nature and an unforgettable stay",
        "villa": "Villa",
        "cottage": "Wood Cabin",
        "villa_desc": "A comfortable stay for families and friends",
        "cottage_desc": "A cozy escape for couples",
        "gallery": "Photo Gallery",
        "faq": "Frequently Asked Questions",
        "reservation": "Reservations",
        "reservation_text": "Contact us directly or book through your preferred platform.",
        "location": "Our Location",
        "whatsapp": "Book via WhatsApp",
        "booking": "Book on Booking.com",
        "airbnb": "Book on Airbnb",
        "home": "Home",
        "choose_question": "Choose a question:",
        "explore_villa": "Explore Villa",
        "explore_cottage": "Explore Wood Cabin",
        "admin": "Administrator",
        "login": "Log in",
        "logout": "Log out",
        "password": "Password",
        "upload": "Upload",
        "delete": "Delete",
        "blocked": "Unavailable dates",
        "select_date": "Select a date",
        "block": "Block date",
        "unblock": "Make date available",
        "upload_hint": "Choose an image to upload",
        "no_photos": "No photos have been uploaded yet.",
        "admin_panel": "Admin Panel",
        "villa_calendar": "Villa Calendar",
        "cottage_calendar": "Wood Cabin Calendar",
        "wrong_password": "Incorrect password.",
        "supabase_missing": "Could not connect to Supabase. Check Secrets.",
        "month": "Month",
        "year": "Year",
        "available": "Available",
        "unavailable": "Unavailable"
    }
}

T = TEXT[lang]


# ==================================================
# SUPABASE PHOTO FUNCTIONS
# ==================================================

def get_public_image(storage_path):
    if not SUPABASE_READY:
        return None

    try:
        return supabase.storage.from_(BUCKET).get_public_url(
            storage_path
        )
    except Exception:
        return None


def upload_image(storage_path, uploaded_file):
    extension = Path(uploaded_file.name).suffix.lower()

    if extension not in [".jpg", ".jpeg", ".png", ".webp"]:
        raise ValueError("Unsupported image format.")

    supabase.storage.from_(BUCKET).upload(
        storage_path,
        uploaded_file.getvalue(),
        file_options={
            "content-type": uploaded_file.type,
            "upsert": "true"
        }
    )


def get_site_image(image_name):
    filenames = {
        "logo": "site/logo.png",
        "cover": "site/cover.jpg"
    }

    return get_public_image(filenames[image_name])


def get_photos(accommodation):
    if not SUPABASE_READY:
        return []

    try:
        files = supabase.storage.from_(BUCKET).list(accommodation)

        photos = []

        for file in files:
            filename = file.get("name", "")

            if filename.lower().endswith(
                (".jpg", ".jpeg", ".png", ".webp")
            ):
                path = f"{accommodation}/{filename}"

                photos.append({
                    "name": filename,
                    "path": path,
                    "url": get_public_image(path)
                })

        return sorted(photos, key=lambda item: item["name"])

    except Exception:
        return []


def show_gallery(accommodation):
    photos = get_photos(accommodation)

    if not photos:
        st.info(T["no_photos"])
        return

    for start in range(0, len(photos), 3):
        cols = st.columns(3, gap="medium")

        for col, photo in zip(cols, photos[start:start + 3]):
            with col:
                st.image(photo["url"], use_container_width=True)


def show_card_photo(accommodation):
    photos = get_photos(accommodation)

    if photos:
        st.image(photos[0]["url"], use_container_width=True)
    else:
        st.markdown(
            """
            <div style="
                height:260px;
                background:#E8E6DD;
                border-radius:11px;
                display:flex;
                align-items:center;
                justify-content:center;
                color:#526457;
                font-size:15px;">
                Villa Vejini
            </div>
            """,
            unsafe_allow_html=True
        )


# ==================================================
# CALENDAR DATABASE FUNCTIONS
# ==================================================

def get_blocked_dates(accommodation):
    if not SUPABASE_READY:
        return set()

    try:
        result = (
            supabase.table("blocked_dates")
            .select("blocked_date")
            .eq("accommodation", accommodation)
            .execute()
        )

        return {
            str(item["blocked_date"])
            for item in result.data
        }

    except Exception as error:
        st.error(f"Calendar database error: {error}")
        return set()


def block_date(accommodation, selected_date):
    existing = get_blocked_dates(accommodation)

    if selected_date.isoformat() in existing:
        return

    supabase.table("blocked_dates").insert({
        "accommodation": accommodation,
        "blocked_date": selected_date.isoformat()
    }).execute()


def unblock_date(accommodation, selected_date):
    (
        supabase.table("blocked_dates")
        .delete()
        .eq("accommodation", accommodation)
        .eq("blocked_date", selected_date.isoformat())
        .execute()
    )


# ==================================================
# CALENDAR DISPLAY — PUBLIC AND ADMIN
# ==================================================

def render_calendar(accommodation, public=True):
    blocked = get_blocked_dates(accommodation)

    today = date.today()

    month_names = (
        [
            "იანვარი", "თებერვალი", "მარტი", "აპრილი",
            "მაისი", "ივნისი", "ივლისი", "აგვისტო",
            "სექტემბერი", "ოქტომბერი", "ნოემბერი", "დეკემბერი"
        ]
        if lang == "GE"
        else list(calendar.month_name)[1:]
    )

    col1, col2 = st.columns(2)

    with col1:
        selected_month_name = st.selectbox(
            T["month"],
            month_names,
            index=today.month - 1,
            key=f"{'public' if public else 'admin'}_month_{accommodation}"
        )

    with col2:
        selected_year = st.selectbox(
            T["year"],
            list(range(today.year - 1, today.year + 6)),
            index=1,
            key=f"{'public' if public else 'admin'}_year_{accommodation}"
        )

    selected_month = month_names.index(selected_month_name) + 1

    days = (
        ["ორშ", "სამ", "ოთხ", "ხუთ", "პარ", "შაბ", "კვი"]
        if lang == "GE"
        else ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    )

    html_calendar = """
    <style>
    .vejini-calendar {
        display:grid;
        grid-template-columns:repeat(7,1fr);
        gap:6px;
        margin:15px 0 25px 0;
    }
    .vejini-day {
        min-height:43px;
        border-radius:7px;
        display:flex;
        align-items:center;
        justify-content:center;
        font-family:Montserrat,sans-serif;
        font-size:14px;
        background:#E9EEE8;
        color:#263D32;
    }
    .vejini-weekday {
        background:transparent;
        color:#526457;
        font-weight:700;
        min-height:30px;
    }
    .vejini-blocked {
        background:#D9A39B;
        color:#612C25;
        text-decoration:line-through;
    }
    .vejini-empty {
        background:transparent;
    }
    </style>
    <div class="vejini-calendar">
    """

    for day_name in days:
        html_calendar += (
            f'<div class="vejini-day vejini-weekday">'
            f'{day_name}</div>'
        )

    for week in calendar.monthcalendar(selected_year, selected_month):
        for day_number in week:
            if day_number == 0:
                html_calendar += (
                    '<div class="vejini-day vejini-empty"></div>'
                )
            else:
                date_string = date(
                    selected_year,
                    selected_month,
                    day_number
                ).isoformat()

                css_class = (
                    "vejini-blocked"
                    if date_string in blocked
                    else ""
                )

                html_calendar += (
                    f'<div class="vejini-day {css_class}">'
                    f'{day_number}</div>'
                )

    html_calendar += "</div>"

    components.html(
        html_calendar,
        height=390,
        scrolling=False
    )

    st.markdown(
        f"""
        <div style="
            display:flex;
            gap:18px;
            justify-content:center;
            flex-wrap:wrap;
            font-size:13px;
            color:#526457;">
            <span>🟩 {T["available"]}</span>
            <span>🟥 {T["unavailable"]}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    return blocked


def show_public_calendar(accommodation, title):
    st.subheader(title)

    if not SUPABASE_READY:
        st.warning(T["supabase_missing"])
        return

    render_calendar(accommodation, public=True)


def show_admin_calendar(accommodation, title):
    st.subheader(title)

    if not SUPABASE_READY:
        st.warning(T["supabase_missing"])
        return

    blocked = render_calendar(accommodation, public=False)

    st.divider()

    selected_date = st.date_input(
        T["select_date"],
        value=date.today(),
        key=f"date_{accommodation}"
    )

    selected_string = selected_date.isoformat()

    if selected_string in blocked:
        st.warning(
            "ეს დღე უკვე დაკავებულია."
            if lang == "GE"
            else "This date is already unavailable."
        )

        if st.button(T["unblock"], key=f"unblock_{accommodation}"):
            try:
                unblock_date(accommodation, selected_date)
                st.success(
                    "დღე გათავისუფლდა."
                    if lang == "GE"
                    else "Date is now available."
                )
                st.rerun()
            except Exception as error:
                st.error(str(error))

    else:
        if st.button(T["block"], key=f"block_{accommodation}"):
            try:
                block_date(accommodation, selected_date)
                st.success(
                    "დღე დაიბლოკა."
                    if lang == "GE"
                    else "Date blocked."
                )
                st.rerun()
            except Exception as error:
                st.error(str(error))

    if blocked:
        st.write(T["blocked"] + ":")

        for blocked_day in sorted(blocked):
            st.write("🔴 " + blocked_day)


# ==================================================
# DESIGN
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Montserrat', sans-serif;
}

.stApp {
    background-color: #F7F5EF;
    color: #263D32;
}

.block-container {
    max-width: 1550px;
    padding-top: 2.7rem;
    padding-bottom: 3rem;
    padding-left: 3rem;
    padding-right: 3rem;
}

h1, h2, h3 {
    color: #263D32 !important;
    font-family: 'Playfair Display', serif !important;
}

h1 {
    text-align: center;
}

h2 {
    text-align: center;
    margin-top: 35px !important;
}

p {
    color: #526457;
}

div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] button {
    min-height: 40px;
    border-radius: 7px;
    font-weight: 600;
}

div.stButton > button {
    background-color: #8B5E3C !important;
    color: white !important;
    border: 1px solid #8B5E3C !important;
    border-radius: 7px;
    font-family: 'Montserrat', sans-serif;
    font-weight: 500;
    transition: 0.2s ease;
}

div.stButton > button:hover {
    background-color: #70482F !important;
    color: white !important;
    border-color: #70482F !important;
}

div.stButton > button[kind="primary"] {
    background-color: #8B5E3C !important;
    color: white !important;
    border-color: #8B5E3C !important;
}

div.stButton > button[kind="secondary"] {
    background-color: transparent !important;
    color: #8B5E3C !important;
    border: 1px solid #8B5E3C !important;
}

div.stButton > button[kind="secondary"]:hover {
    background-color: #8B5E3C !important;
    color: white !important;
}

div[data-testid="stHorizontalBlock"] div[data-testid="stImage"] img {
    width: 100%;
    height: 260px;
    aspect-ratio: 4 / 3;
    object-fit: cover;
    border-radius: 11px;
}

div[data-testid="stImage"] img {
    border-radius: 12px;
}

div[data-testid="stLinkButton"] a {
    border-radius: 8px;
    font-weight: 600;
    min-height: 45px;
    transition: 0.2s ease;
}

div[data-testid="stLinkButton"] a[href*="wa.me"] {
    background-color: #25D366 !important;
    border-color: #25D366 !important;
    color: white !important;
}

div[data-testid="stLinkButton"] a[href*="booking.com"] {
    background-color: #003B95 !important;
    border-color: #003B95 !important;
    color: white !important;
}

div[data-testid="stLinkButton"] a[href*="airbnb.com"] {
    background-color: #FF385C !important;
    border-color: #FF385C !important;
    color: white !important;
}

div[data-testid="stLinkButton"] a:hover {
    opacity: 0.85;
}

div[data-testid="stSelectbox"] label {
    color: #344F40;
    font-weight: 600;
}

.footer-text {
    text-align: center;
    color: #7A867E;
    font-size: 12px;
    padding-top: 30px;
    margin-top: 40px;
    border-top: 1px solid #E4E5DD;
}

@media (max-width: 800px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
        padding-top: 1.5rem;
    }

    div[data-testid="stHorizontalBlock"] div[data-testid="stImage"] img {
        height: 180px;
    }

    h1 {
        font-size: 32px !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# RESERVATION LINKS
# ==================================================

VILLA_BOOKING = (
    "https://www.booking.com/hotel/ge/villa-vejini-mamkoda1.en-gb.html"
    "?aid=1263239&label=PShare-Pulse-xZQhGY%401796211595"
    "&sid=9978f2c0824f649bc791419d2bc6467f"
    "&dist=0&group_adults=1&group_children=0"
    "&keep_landing=1&no_rooms=1&sb_price_type=total&type=total&"
)

VILLA_AIRBNB = (
    "https://www.airbnb.com/rooms/878094584673757643"
    "?source_impression_id=p3_1796213175_P3C9AYmjUdRq3VfQ"
)

CABIN_BOOKING = (
    "https://www.booking.com/hotel/ge/villa-vejini-cabin-mamkoda1.en-gb.html"
    "?aid=1263239&label=PShare-Pulse-BS2WFl%401796212522"
    "&sid=9978f2c0824f649bc791419d2bc6467f"
    "&dist=0&group_adults=1&group_children=0"
    "&keep_landing=1&no_rooms=1&sb_price_type=total&type=total&"
)

CABIN_AIRBNB = (
    "https://www.airbnb.com/rooms/878994525346748095"
    "?source_impression_id=p3_1796213126_P3_jA-szwnxUSmjr"
)


def whatsapp_link(accommodation):
    if lang == "EN":
        message = (
            "Hello! I would like to make a reservation "
            f"at Villa Vejini. Accommodation: {accommodation}"
        )
    else:
        message = (
            "გამარჯობა! მსურს Villa Vejini-ში დაჯავშნა. "
            f"საცხოვრებელი: {accommodation}"
        )

    return "https://wa.me/995599986445?text=" + quote(message)


# ==================================================
# ==================================================
# VILLA AND WOOD CABIN FAQ / CHATBOT DATA
# ==================================================

VILLA_FAQ = {
    "GE": [
            ('არის თუ არა ვილა და Wood Cabin ერთმანეთისგან იზოლირებული?', 'დიახ. ვილა და Wood Cabin ერთმანეთისგან სრულად იზოლირებულია. ორივეს აქვს დამოუკიდებელი შიდა და გარე სივრცე, რაც სტუმრებს პირადულობასა და მშვიდ დასვენებას უზრუნველყოფს.'),
            ('სად მდებარეობს Villa Vejini?', 'Villa Vejini მდებარეობს მამკოდაში, ვეჯინის დასახლებაში, თბილისის ეროვნული პარკის მიმდებარედ.'),
            ('რამდენად შორს არის ვილა თბილისიდან?', 'ვილა მდებარეობს თბილისის გლდანის მხრიდან გასასვლელიდან დაახლოებით 3 კილომეტრში.'),
            ('რამდენ სტუმარზეა გათვლილი ვილა?', 'ვილა გათვლილია 6–7 სტუმარზე და ქირავდება მთლიანად, როგორც ერთი საცხოვრებელი.'),
            ('რამდენი საძინებელი აქვს ვილას?', 'ვილას აქვს სამი საძინებელი. თითოეულ საძინებელს საკუთარი სააბაზანო აქვს.'),
            ('აქვს თუ არა ვილას ჯაკუზი?', 'დიახ. ვილას აქვს პანორამული ჯაკუზი, საიდანაც მთებისა და დედაქალაქის ხედები იშლება.'),
            ('არის თუ არა აუზი?', 'დიახ. ვილას აქვს გარე აუზი, რომლის ზომაა 9 x 4 მეტრი. აუზი ხელმისაწვდომია ზაფხულის სეზონზე.'),
            ('არის თუ არა საუნა?', 'დიახ, ვილაში ხელმისაწვდომია საუნა.'),
            ('აქვს თუ არა ვილას ბუხარი?', 'დიახ. ბუხარი არის მისაღებ ოთახში. ასევე არის გადახურული პავილიონი გარე ბუხრით.'),
            ('არის თუ არა მწვადის მოსამზადებელი ადგილი?', 'დიახ, ვილას აქვს მწვადის მოსამზადებელი სივრცე.'),
            ('აქვს თუ არა ვილას კერძო ეზო?', 'დიახ. ვილას აქვს ფართო კერძო ეზო.'),
            ('ვისთვის არის ვილა შესაფერისი?', 'ვილა შესაფერისია ოჯახური დასვენებისთვის, მეგობრების ჯგუფისთვის და ბუნებაში მშვიდი დროის გასატარებლად.'),
            ('შეუძლია თუ არა მცირე ჯგუფს ვილის დაჯავშნა?', '2–4 სტუმრის შემთხვევაში შეგიძლიათ დაუკავშირდეთ მფლობელს ფასისა და პირობების შესათანხმებლად.'),
            ('როგორ განისაზღვრება ვილის ფასი?', 'ფასი დამოკიდებულია სტუმრების რაოდენობასა და შერჩეულ თარიღებზე. ზუსტი ღირებულება გადაამოწმეთ დაჯავშნის პლატფორმებზე ან მფლობელთან.'),
            ('რომელია Check-in და Check-out დრო?', 'Check-in შესაძლებელია 14:00 საათიდან, ხოლო Check-out უნდა შესრულდეს 12:00 საათამდე.'),
            ('არის თუ არა Wi-Fi?', 'დიახ, ვილაში ხელმისაწვდომია Wi-Fi.'),
            ('შედის თუ არა საუზმე ფასში?', 'საუზმე ფასში არ შედის. კვების საკითხის შეთანხმება შესაძლებელია მფლობელთან წინასწარ.'),
            ('არის თუ არა ახლომახლო რესტორანი?', 'ახლომდებარე რესტორნების შესახებ დადასტურებული ინფორმაცია ამჟამად არ გვაქვს. კვების ვარიანტების გასარკვევად დაუკავშირდით მფლობელს.'),
            ('შესაძლებელია თუ არა ღონისძიების ან დაბადების დღის გამართვა?', 'ღონისძიების ან დაბადების დღის გამართვის საკითხი წინასწარ უნდა შეათანხმოთ მფლობელთან.'),
            ('შესაძლებელია თუ არა შინაური ცხოველების წამოყვანა?', 'შინაური ცხოველების მიღების პირობები წინასწარ უნდა შეათანხმოთ მფლობელთან.'),
            ('როგორ შეიძლება ვილის დაჯავშნა?', 'ვილის დაჯავშნა შეგიძლიათ Booking.com-ის ან Airbnb-ის ბმულებით, ან უშუალოდ მფლობელთან დაკავშირების გზით.')
        ],
    "EN": [
            ('Are the Villa and Wood Cabin completely separate from each other?', 'Yes. The Villa and Wood Cabin are fully separate from each other. Each has its own indoor and outdoor spaces, providing privacy and a peaceful stay.'),
            ('Where is Villa Vejini located?', 'Villa Vejini is located in Mamkoda, in the Vejini settlement, near Tbilisi National Park.'),
            ('How far is the Villa from Tbilisi?', 'The Villa is approximately 3 km from the Tbilisi exit on the Gldani side.'),
            ('How many guests can the Villa accommodate?', 'The Villa accommodates 6–7 guests and is rented as one entire property.'),
            ('How many bedrooms does the Villa have?', 'The Villa has three bedrooms, each with its own private bathroom.'),
            ('Does the Villa have a jacuzzi?', 'Yes. The Villa has a panoramic jacuzzi with views of the mountains and the capital.'),
            ('Is there a swimming pool?', 'Yes. The Villa has an outdoor swimming pool measuring 9 x 4 metres. The pool is available during the summer season.'),
            ('Is a sauna available?', 'Yes, a sauna is available at the Villa.'),
            ('Does the Villa have a fireplace?', 'Yes. There is a fireplace in the living room, as well as a covered gazebo with an outdoor fireplace.'),
            ('Is there a barbecue area?', 'Yes, the Villa has a barbecue area.'),
            ('Does the Villa have a private yard?', 'Yes. The Villa has a spacious private yard.'),
            ('Who is the Villa suitable for?', 'The Villa is suitable for family holidays, groups of friends and guests who want to relax in nature.'),
            ('Can smaller groups book the Villa?', 'Groups of 2–4 guests can contact the owner to discuss the price and conditions.'),
            ('How is the Villa price determined?', 'The price depends on the number of guests and the selected dates. Please check the booking platforms or contact the owner for the exact price.'),
            ('What are the check-in and check-out times?', 'Check-in is from 2:00 PM, and check-out is by 12:00 PM.'),
            ('Is Wi-Fi available?', 'Yes, Wi-Fi is available at the Villa.'),
            ('Is breakfast included?', 'Breakfast is not included. Meals may be arranged with the owner in advance.'),
            ('Are there any restaurants nearby?', 'We do not currently have confirmed information about nearby restaurants. Please contact the owner to discuss meal options.'),
            ('Can we organize an event or birthday celebration?', 'Any event or birthday celebration must be discussed with the owner in advance.'),
            ('Are pets allowed?', 'Pet policies and conditions must be discussed with the owner in advance.'),
            ('How can I book the Villa?', 'You can book the Villa through the Booking.com or Airbnb links, or by contacting the owner directly.')
        ]
}

CABIN_FAQ = {
    "GE": [
            ('არის თუ არა ვილა და Wood Cabin ერთმანეთისგან იზოლირებული?', 'დიახ. ვილა და Wood Cabin ერთმანეთისგან სრულად იზოლირებულია. ორივეს აქვს დამოუკიდებელი შიდა და გარე სივრცე, რაც სტუმრებს პირადულობასა და მშვიდ დასვენებას უზრუნველყოფს.'),
            ('სად მდებარეობს Wood Cabin?', 'Wood Cabin მდებარეობს Villa Vejini-ის ტერიტორიაზე, მამკოდაში, ვეჯინის დასახლებაში, თბილისის ეროვნული პარკის მიმდებარედ.'),
            ('რამდენ სტუმარზეა გათვლილი კოტეჯი?', 'კოტეჯი განკუთვნილია ორი სტუმრისთვის და განსაკუთრებით შესაფერისია წყვილებისთვის.'),
            ('რამდენი საძინებელი აქვს კოტეჯს?', 'კოტეჯს აქვს ერთი მყუდრო საძინებელი.'),
            ('აქვს თუ არა კოტეჯს ჯაკუზი?', 'დიახ. კოტეჯს აქვს შიდა ჯაკუზი და გარე კედრის ხის ჯაკუზი.'),
            ('რა განსხვავებაა შიდა და გარე ჯაკუზებს შორის?', 'კოტეჯში არის ორი განსხვავებული ჯაკუზი: ერთი განთავსებულია შენობის შიგნით, მეორე კი გარეთ — კედრის ხის ჯაკუზის სახით.'),
            ('არის თუ არა საუნა?', 'დიახ, კოტეჯის სტუმრებისთვის ხელმისაწვდომია საუნა.'),
            ('აქვს თუ არა კოტეჯს ბუხარი?', 'დიახ, კოტეჯში არის ბუხარი.'),
            ('აქვს თუ არა კოტეჯს კერძო ეზო?', 'დიახ. კოტეჯს აქვს საკუთარი, განმარტოებული ეზო.'),
            ('არის თუ არა გარე დასასვენებელი სივრცე?', 'დიახ, კოტეჯს აქვს გარე დასასვენებელი სივრცე.'),
            ('არის თუ არა მწვადის მოსამზადებელი ადგილი?', 'დიახ, კოტეჯს აქვს მწვადის მოსამზადებელი ადგილი.'),
            ('ვისთვის არის კოტეჯი შესაფერისი?', 'კოტეჯი განსაკუთრებით შესაფერისია წყვილებისთვის, რომანტიკული დასვენებისა და ბუნებაში მშვიდი დროის გასატარებლად.'),
            ('შესაძლებელია თუ არა ორზე მეტი სტუმრის განთავსება?', 'კოტეჯი გათვლილია ორ სტუმარზე. დამატებითი სტუმრების განთავსების პირობები წინასწარ უნდა დააზუსტოთ მფლობელთან.'),
            ('როგორ განისაზღვრება კოტეჯის ფასი?', 'ფასი დამოკიდებულია შერჩეულ თარიღებზე. ზუსტი ღირებულება გადაამოწმეთ დაჯავშნის პლატფორმებზე ან მფლობელთან.'),
            ('რომელია Check-in და Check-out დრო?', 'Check-in შესაძლებელია 14:00 საათიდან, ხოლო Check-out უნდა შესრულდეს 12:00 საათამდე.'),
            ('არის თუ არა Wi-Fi?', 'დიახ, კოტეჯში ხელმისაწვდომია Wi-Fi.'),
            ('შედის თუ არა საუზმე ფასში?', 'საუზმე ფასში არ შედის. კვების საკითხის შეთანხმება შესაძლებელია მფლობელთან წინასწარ.'),
            ('არის თუ არა ახლომახლო რესტორანი?', 'ახლომდებარე რესტორნების შესახებ დადასტურებული ინფორმაცია ამჟამად არ გვაქვს. კვების ვარიანტების გასარკვევად დაუკავშირდით მფლობელს.'),
            ('შესაძლებელია თუ არა შინაური ცხოველების წამოყვანა?', 'შინაური ცხოველების მიღების პირობები წინასწარ უნდა შეათანხმოთ მფლობელთან.'),
            ('როგორ შეიძლება კოტეჯის დაჯავშნა?', 'კოტეჯის დაჯავშნა შეგიძლიათ Booking.com-ის ან Airbnb-ის ბმულებით, ან უშუალოდ მფლობელთან დაკავშირების გზით.'),
            ('როგორ შევამოწმო კოტეჯის თავისუფალი თარიღები?', 'თავისუფალი თარიღების შესამოწმებლად გამოიყენეთ Booking.com-ის ან Airbnb-ის ბმულები, ან დაუკავშირდით მფლობელს.')
        ],
    "EN": [
            ('Are the Villa and Wood Cabin completely separate from each other?', 'Yes. The Villa and Wood Cabin are fully separate from each other. Each has its own indoor and outdoor spaces, providing privacy and a peaceful stay.'),
            ('Where is the Wood Cabin located?', 'The Wood Cabin is located on the Villa Vejini property in Mamkoda, in the Vejini settlement, near Tbilisi National Park.'),
            ('How many guests can the cabin accommodate?', 'The cabin is designed for two guests and is especially suitable for couples.'),
            ('How many bedrooms does the cabin have?', 'The cabin has one cozy bedroom.'),
            ('Does the cabin have a jacuzzi?', 'Yes. The cabin has an indoor jacuzzi and an outdoor cedar wood jacuzzi.'),
            ('What is the difference between the indoor and outdoor jacuzzis?', 'The cabin has two separate jacuzzis: one indoors and another outdoors, in the form of a cedar wood jacuzzi.'),
            ('Is a sauna available?', 'Yes, a sauna is available to guests staying in the cabin.'),
            ('Does the cabin have a fireplace?', 'Yes, the cabin has a fireplace.'),
            ('Does the cabin have a private yard?', 'Yes. The cabin has its own secluded private yard.'),
            ('Is there an outdoor seating area?', 'Yes, the cabin has an outdoor seating area.'),
            ('Is there a barbecue area?', 'Yes, the cabin has a barbecue area.'),
            ('Who is the cabin suitable for?', 'The cabin is especially suitable for couples, romantic getaways and peaceful stays surrounded by nature.'),
            ('Can more than two guests stay in the cabin?', 'The cabin is designed for two guests. Please check with the owner in advance about any possibility of additional guests.'),
            ('How is the cabin price determined?', 'The price depends on the selected dates. Please check the booking platforms or contact the owner for the exact price.'),
            ('What are the check-in and check-out times?', 'Check-in is from 2:00 PM, and check-out is by 12:00 PM.'),
            ('Is Wi-Fi available?', 'Yes, Wi-Fi is available in the cabin.'),
            ('Is breakfast included?', 'Breakfast is not included. Meals may be arranged with the owner in advance.'),
            ('Are there any restaurants nearby?', 'We do not currently have confirmed information about nearby restaurants. Please contact the owner to discuss meal options.'),
            ('Are pets allowed?', 'Pet policies and conditions must be discussed with the owner in advance.'),
            ('How can I book the cabin?', 'You can book the cabin through the Booking.com or Airbnb links, or by contacting the owner directly.'),
            ("How can I check the cabin's availability?", 'To check available dates, use the Booking.com or Airbnb links, or contact the owner directly.')
        ]
}

# COMMON FUNCTIONS
# ==================================================

def back_button():
    if st.button("← " + T["home"], key="back_home"):
        navigate("home")


def page_title(title):
    st.title(title)


def section_title(title):
    st.header(title)


def show_chatbot(accommodation):
    questions = VILLA_FAQ[lang] if accommodation == "villa" else CABIN_FAQ[lang]
    labels = [item[0] for item in questions]

    selected = st.selectbox(
        T["choose_question"],
        labels,
        index=None,
        placeholder=T["choose_question"],
        key=f"{accommodation}_chatbot_{lang}"
    )

    if selected:
        answer = next(
            answer for question, answer in questions
            if question == selected
        )
        st.info(answer)


def show_reservations(accommodation, booking_url=None, airbnb_url=None):
    st.write(T["reservation_text"])

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        st.link_button(
            T["whatsapp"],
            whatsapp_link(accommodation),
            use_container_width=True
        )

    with col2:
        if booking_url:
            st.link_button(
                T["booking"],
                booking_url,
                use_container_width=True
            )

    with col3:
        if airbnb_url:
            st.link_button(
                T["airbnb"],
                airbnb_url,
                use_container_width=True
            )


def show_footer():
    st.divider()
    st.markdown(
        '<div class="footer-text">Villa Vejini</div>',
        unsafe_allow_html=True
    )


# ==================================================
# ADMIN AUTHENTICATION
# ==================================================

def admin_login():
    st.title(T["admin_panel"])

    if st.session_state.get("admin_logged_in", False):
        return True

    with st.form("admin_login_form"):
        password = st.text_input(
            T["password"],
            type="password"
        )

        submitted = st.form_submit_button(T["login"])

    if submitted:
        try:
            correct_password = st.secrets["admin"]["password"]

            if password == correct_password:
                st.session_state["admin_logged_in"] = True
                st.rerun()
            else:
                st.error(T["wrong_password"])

        except Exception:
            st.error(
                "Admin password is not configured in Streamlit Secrets."
            )

    return False


# ==================================================
# ADMIN: LOGO AND COVER
# ==================================================

def admin_site_photo_manager(image_name, title, storage_path):
    st.subheader(title)

    current_url = get_public_image(storage_path)

    if current_url:
        st.image(current_url, use_container_width=True)
    else:
        st.info(
            "ფოტო ჯერ არ არის ატვირთული."
            if lang == "GE"
            else "No image uploaded yet."
        )

    uploaded_file = st.file_uploader(
        T["upload_hint"],
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=False,
        key=f"site_image_{image_name}"
    )

    if st.button(T["upload"], key=f"site_upload_button_{image_name}"):
        if not uploaded_file:
            st.warning(T["upload_hint"])
        else:
            try:
                upload_image(storage_path, uploaded_file)

                st.success(
                    "ფოტო წარმატებით შეიცვალა."
                    if lang == "GE"
                    else "Image successfully replaced."
                )
                st.rerun()

            except Exception as error:
                st.error(f"Upload failed: {error}")


# ==================================================
# ADMIN: GALLERY MANAGER
# ==================================================

def admin_gallery_manager(accommodation, title):
    st.subheader(title)

    uploaded_files = st.file_uploader(
        T["upload_hint"],
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key=f"upload_{accommodation}"
    )

    if st.button(T["upload"], key=f"upload_button_{accommodation}"):
        if not uploaded_files:
            st.warning(T["upload_hint"])
        else:
            try:
                for uploaded_file in uploaded_files:
                    extension = Path(uploaded_file.name).suffix.lower()
                    filename = f"{uuid.uuid4().hex}{extension}"
                    storage_path = f"{accommodation}/{filename}"

                    upload_image(storage_path, uploaded_file)

                st.success(
                    "ფოტოები აიტვირთა."
                    if lang == "GE"
                    else "Photos uploaded successfully."
                )
                st.rerun()

            except Exception as error:
                st.error(f"Upload failed: {error}")

    photos = get_photos(accommodation)

    if not photos:
        st.info(T["no_photos"])
        return

    st.write(
        "ატვირთული ფოტოები:"
        if lang == "GE"
        else "Uploaded photos:"
    )

    for start in range(0, len(photos), 3):
        cols = st.columns(3, gap="medium")

        for col, photo in zip(cols, photos[start:start + 3]):
            with col:
                st.image(photo["url"], use_container_width=True)

                if st.button(
                    "🗑 " + T["delete"],
                    key=f"delete_{accommodation}_{photo['name']}",
                    use_container_width=True
                ):
                    try:
                        supabase.storage.from_(BUCKET).remove([
                            photo["path"]
                        ])

                        st.success(
                            "ფოტო წაიშალა."
                            if lang == "GE"
                            else "Photo deleted."
                        )
                        st.rerun()

                    except Exception as error:
                        st.error(f"Delete failed: {error}")


# ==================================================
# LANGUAGE SWITCHER
# ==================================================

st.write("")

spacer, ge_col, en_col = st.columns([8, 1, 1])

with ge_col:
    if st.button(
        "GE",
        key="language_ge",
        type="primary" if lang == "GE" else "secondary",
        use_container_width=True
    ):
        change_language("GE")

with en_col:
    if st.button(
        "EN",
        key="language_en",
        type="primary" if lang == "EN" else "secondary",
        use_container_width=True
    ):
        change_language("EN")


# ==================================================
# SUPABASE STATUS
# ==================================================

if not SUPABASE_READY:
    st.error(T["supabase_missing"])
    st.caption(SUPABASE_ERROR or "")


# ==================================================
# HOMEPAGE
# ==================================================

if page == "home":

    logo_url = get_site_image("logo")

    if logo_url:
        st.image(logo_url, width=125)

    page_title("Villa Vejini")

    st.markdown(
        f"<p style='text-align:center'>{T['subtitle']}</p>",
        unsafe_allow_html=True
    )

    st.write("")

    cover_url = get_site_image("cover")

    if cover_url:
        st.image(cover_url, use_container_width=True)
    else:
        st.warning(
            "მთავარი ფოტო ჯერ არ არის ატვირთული."
            if lang == "GE"
            else "Main cover photo has not been uploaded yet."
        )

    section_title(
        "აირჩიეთ საცხოვრებელი" if lang == "GE"
        else "Choose Your Accommodation"
    )

    villa_col, cottage_col = st.columns(2, gap="large")

    with villa_col:
        show_card_photo("villa")

        st.markdown(
            f"<h3 style='text-align:center'>{T['villa']}</h3>",
            unsafe_allow_html=True
        )

        st.markdown(
            f"<p style='text-align:center'>{T['villa_desc']}</p>",
            unsafe_allow_html=True
        )

        if st.button(
            T["explore_villa"] + " →",
            key="open_villa",
            use_container_width=True
        ):
            navigate("villa")

    with cottage_col:
        show_card_photo("cottage")

        st.markdown(
            f"<h3 style='text-align:center'>{T['cottage']}</h3>",
            unsafe_allow_html=True
        )

        st.markdown(
            f"<p style='text-align:center'>{T['cottage_desc']}</p>",
            unsafe_allow_html=True
        )

        if st.button(
            T["explore_cottage"] + " →",
            key="open_cottage",
            use_container_width=True
        ):
            navigate("cottage")

    section_title(T["location"])

    components.html(
        """
        <iframe
            src="https://www.google.com/maps?q=41.847355,44.846813&output=embed"
            width="100%"
            height="520"
            style="border:0; border-radius:14px; display:block;"
            loading="lazy"
            allowfullscreen>
        </iframe>
        """,
        height=535,
        scrolling=False
    )

    show_footer()

    if st.button(T["admin"], key="home_admin", type="secondary"):
        navigate("admin")


# ==================================================
# VILLA PAGE
# ==================================================

elif page == "villa":

    back_button()

    page_title(T["villa"] + " Vejini")

    section_title(T["gallery"])
    show_gallery("villa")

    section_title(T["villa_calendar"])
    show_public_calendar("villa", T["villa_calendar"])

    section_title(T["faq"])
    show_chatbot("villa")

    section_title(T["reservation"])

    show_reservations(
        "Villa",
        VILLA_BOOKING,
        VILLA_AIRBNB
    )

    show_footer()


# ==================================================
# WOOD CABIN PAGE
# ==================================================

elif page == "cottage":

    back_button()

    page_title(T["cottage"])

    section_title(T["gallery"])
    show_gallery("cottage")

    section_title(T["cottage_calendar"])
    show_public_calendar("cottage", T["cottage_calendar"])

    section_title(T["faq"])
    show_chatbot("cottage")

    section_title(T["reservation"])
    show_reservations("Wood Cabin", CABIN_BOOKING, CABIN_AIRBNB)

    show_footer()


# ==================================================
# ADMIN PAGE
# ==================================================

elif page == "admin":

    back_button()

    if not SUPABASE_READY:
        st.error(T["supabase_missing"])

    elif admin_login():

        st.success(
            "ადმინისტრატორის რეჟიმი აქტიურია."
            if lang == "GE"
            else "Administrator mode is active."
        )

        if st.button(T["logout"]):
            st.session_state["admin_logged_in"] = False
            st.rerun()

        st.divider()

        st.header(
            "ლოგოსა და მთავარი ფოტოს მართვა"
            if lang == "GE"
            else "Logo and Main Cover Management"
        )

        admin_site_photo_manager(
            "logo",
            "ლოგო" if lang == "GE" else "Logo",
            "site/logo.png"
        )

        st.divider()

        admin_site_photo_manager(
            "cover",
            "მთავარი გარეკანის ფოტო"
            if lang == "GE"
            else "Main Cover Photo",
            "site/cover.jpg"
        )

        st.divider()

        st.header(
            "გალერეების მართვა"
            if lang == "GE"
            else "Gallery Management"
        )

        villa_tab, cottage_tab = st.tabs([
            T["villa"],
            T["cottage"]
        ])

        with villa_tab:
            admin_gallery_manager(
                "villa",
                T["villa"] + " — " + T["gallery"]
            )

        with cottage_tab:
            admin_gallery_manager(
                "cottage",
                T["cottage"] + " — " + T["gallery"]
            )

        st.divider()

        st.header(
            "კალენდრების მართვა"
            if lang == "GE"
            else "Calendar Management"
        )

        villa_calendar_tab, cottage_calendar_tab = st.tabs([
            T["villa"],
            T["cottage"]
        ])

        with villa_calendar_tab:
            show_admin_calendar(
                "villa",
                T["villa_calendar"]
            )

        with cottage_calendar_tab:
            show_admin_calendar(
                "cottage",
                T["cottage_calendar"]
            )

        show_footer()
