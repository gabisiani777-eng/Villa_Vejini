import calendar
import hmac
import io
import json
import logging
import time
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import quote

import requests
import streamlit as st
import streamlit.components.v1 as components
from icalendar import Calendar
from PIL import Image, ImageOps
from supabase import create_client

logger = logging.getLogger("vejini")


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
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")
SITE_IMAGES = {"logo": "site/logo.png", "cover": "site/cover.jpg"}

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
# Public pages read with the anon key (if configured),
# only the admin panel writes with the service_role key.
# ==================================================

@st.cache_resource
def get_clients():
    section = st.secrets["supabase"]
    url = section["url"]
    admin_key = section["service_role_key"]
    public_key = section.get("anon_key", admin_key)
    return create_client(url, public_key), create_client(url, admin_key)


try:
    supabase_public, supabase_admin = get_clients()
    SUPABASE_READY = True
    SUPABASE_ERROR = None
except Exception as error:
    supabase_public = supabase_admin = None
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
        "select_range": "აირჩიეთ თარიღი ან პერიოდი",
        "block": "დაკავება",
        "unblock": "გათავისუფლება",
        "upload_hint": "აირჩიეთ ფოტო ასატვირთად",
        "no_photos": "ფოტოები ჯერ არ არის ატვირთული.",
        "admin_panel": "მართვის პანელი",
        "villa_calendar": "ვილას კალენდარი",
        "cottage_calendar": "კოტეჯის კალენდარი",
        "wrong_password": "პაროლი არასწორია.",
        "locked": "ბევრი არასწორი ცდა. სცადეთ ერთ წუთში.",
        "supabase_missing": "Supabase-თან კავშირი ვერ დამყარდა. შეამოწმეთ Secrets.",
        "calendar_error": "კალენდარი დროებით მიუწვდომელია. დაჯავშნის პლატფორმებზე შეამოწმეთ თარიღები.",
        "calendar_note": "კალენდარი საინფორმაციოა. ზუსტი ხელმისაწვდომობა დაადასტურეთ დაჯავშნისას.",
        "month": "თვე",
        "year": "წელი",
        "available": "თავისუფალი",
        "unavailable": "დაკავებული",
        "platform": "დაკავებული პლატფორმიდან",
        "refresh_platforms": "პლატფორმების კალენდრის განახლება",
        "move_first": "პირველად დაყენება",
        "move_left": "უფრო ადრე",
        "move_right": "უფრო გვიან",
        "confirm_delete": "დადასტურება",
        "cancel": "გაუქმება",
        "days": "დღე",
        "past_blocked": "წარსული დაკავებული დღეები"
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
        "select_range": "Select a date or a date range",
        "block": "Block",
        "unblock": "Make available",
        "upload_hint": "Choose an image to upload",
        "no_photos": "No photos have been uploaded yet.",
        "admin_panel": "Admin Panel",
        "villa_calendar": "Villa Calendar",
        "cottage_calendar": "Wood Cabin Calendar",
        "wrong_password": "Incorrect password.",
        "locked": "Too many wrong attempts. Try again in a minute.",
        "supabase_missing": "Could not connect to Supabase. Check Secrets.",
        "calendar_error": "The calendar is temporarily unavailable. Please check dates on the booking platforms.",
        "calendar_note": "The calendar is for guidance only. Final availability is confirmed when you book.",
        "month": "Month",
        "year": "Year",
        "available": "Available",
        "unavailable": "Unavailable",
        "platform": "Blocked by a booking platform",
        "refresh_platforms": "Refresh platform calendars",
        "move_first": "Set as first",
        "move_left": "Move earlier",
        "move_right": "Move later",
        "confirm_delete": "Confirm",
        "cancel": "Cancel",
        "days": "days",
        "past_blocked": "Past blocked days"
    }
}

T = TEXT[lang]


# ==================================================
# FAQ DATA (faq.json)
# ==================================================

@st.cache_resource
def load_faq():
    path = Path(__file__).with_name("faq.json")
    return json.loads(path.read_text(encoding="utf-8"))


# ==================================================
# ERROR REPORTING
# Errors are logged and kept so the admin panel can show them.
# ==================================================

def remember_error(context, error):
    logger.error("%s: %s", context, error)
    st.session_state["last_error"] = f"{context}: {error}"


# ==================================================
# IMAGES: PROCESSING, STORAGE, LISTING
# ==================================================

def prepare_image(uploaded_file, fmt="WEBP", max_side=1920):
    """Resize and compress an uploaded image. Returns (bytes, content_type)."""
    image = Image.open(uploaded_file)
    image = ImageOps.exif_transpose(image)
    image.thumbnail((max_side, max_side), Image.LANCZOS)

    buffer = io.BytesIO()

    if fmt == "PNG":
        image.save(buffer, "PNG", optimize=True)
        return buffer.getvalue(), "image/png"

    if fmt == "JPEG":
        if image.mode in ("RGBA", "LA", "P"):
            image = image.convert("RGBA")
            background = Image.new("RGB", image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[-1])
            image = background
        elif image.mode != "RGB":
            image = image.convert("RGB")
        image.save(buffer, "JPEG", quality=85, optimize=True, progressive=True)
        return buffer.getvalue(), "image/jpeg"

    if image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGB")
    image.save(buffer, "WEBP", quality=82, method=6)
    return buffer.getvalue(), "image/webp"


def upload_image(storage_path, data, content_type):
    supabase_admin.storage.from_(BUCKET).upload(
        storage_path,
        data,
        file_options={"content-type": content_type, "upsert": "true"}
    )


def get_public_image(storage_path):
    if not SUPABASE_READY:
        return None

    try:
        return supabase_public.storage.from_(BUCKET).get_public_url(storage_path)
    except Exception as error:
        remember_error("public url", error)
        return None


@st.cache_data(ttl=120, show_spinner=False)
def _site_versions():
    files = supabase_public.storage.from_(BUCKET).list("site", {"limit": 100})
    return {
        item["name"]: item.get("updated_at") or item.get("created_at") or ""
        for item in files
    }


def get_site_image(image_name):
    """Logo / cover URL with a version suffix so replaced images show up at once."""
    path = SITE_IMAGES[image_name]
    url = get_public_image(path)

    if not url:
        return None

    try:
        versions = _site_versions()
    except Exception as error:
        remember_error("site images", error)
        return url

    filename = path.split("/", 1)[1]

    if filename not in versions:
        return None

    separator = "" if url.endswith("?") else ("&" if "?" in url else "?")
    return f"{url}{separator}v={quote(str(versions[filename]))}"


def _fetch_photos(accommodation):
    files = supabase_public.storage.from_(BUCKET).list(
        accommodation, {"limit": 1000}
    )

    photos = []

    for file in files:
        filename = file.get("name", "")

        if filename.lower().endswith(IMAGE_EXTENSIONS):
            path = f"{accommodation}/{filename}"
            photos.append({
                "name": filename,
                "path": path,
                "url": get_public_image(path)
            })

    return sorted(photos, key=lambda item: item["name"])


@st.cache_data(ttl=120, show_spinner=False)
def _cached_photos(accommodation):
    return _fetch_photos(accommodation)


def get_photos(accommodation, fresh=False):
    if not SUPABASE_READY:
        return []

    try:
        return _fetch_photos(accommodation) if fresh else _cached_photos(accommodation)
    except Exception as error:
        remember_error(f"photos ({accommodation})", error)
        return []


def clear_photo_cache():
    _cached_photos.clear()
    _site_versions.clear()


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
# PHOTO ORDER
# Files are named 000_<id>.webp, 001_<id>.webp ... so the
# first photo is always the card photo on the home page.
# ==================================================

def rest_of(name):
    prefix, separator, rest = name.partition("_")

    if separator and prefix.isdigit() and len(prefix) == 3:
        return rest

    return name


def renumber_photos(accommodation, ordered_names):
    bucket = supabase_admin.storage.from_(BUCKET)

    for index, name in enumerate(ordered_names):
        new_name = f"{index:03d}_{rest_of(name)}"

        if new_name != name:
            bucket.move(f"{accommodation}/{name}", f"{accommodation}/{new_name}")

    clear_photo_cache()


def move_photo(accommodation, name, direction):
    names = [photo["name"] for photo in get_photos(accommodation, fresh=True)]

    if name not in names:
        return

    index = names.index(name)
    names.pop(index)

    if direction == "first":
        names.insert(0, name)
    elif direction == "left":
        names.insert(max(index - 1, 0), name)
    else:
        names.insert(min(index + 1, len(names)), name)

    renumber_photos(accommodation, names)


# ==================================================
# CALENDAR DATA
# Manual days live in Supabase, platform days come from iCal links.
# ==================================================

@st.cache_data(ttl=60, show_spinner=False)
def _cached_manual_blocked(accommodation):
    result = (
        supabase_public.table("blocked_dates")
        .select("blocked_date")
        .eq("accommodation", accommodation)
        .execute()
    )
    return {str(item["blocked_date"]) for item in result.data}


def clear_calendar_cache():
    _cached_manual_blocked.clear()


def ical_urls(accommodation):
    """Optional [ical] section in Streamlit Secrets: villa = [...], cottage = [...]"""
    try:
        urls = st.secrets["ical"].get(accommodation, [])
    except Exception:
        return []

    if isinstance(urls, str):
        return [urls]

    return list(urls)


@st.cache_data(ttl=1800, show_spinner=False)
def _fetch_ical(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    parsed = Calendar.from_ical(response.content)
    days = set()

    for event in parsed.walk("VEVENT"):
        start = event.get("DTSTART")
        end = event.get("DTEND")

        if not start:
            continue

        first = start.dt
        first = first.date() if isinstance(first, datetime) else first

        if end:
            last = end.dt
            last = last.date() if isinstance(last, datetime) else last
        else:
            last = first + timedelta(days=1)

        # DTEND is exclusive: the check-out day stays available.
        current = first
        limit = 0

        while current < last and limit < 800:
            days.add(current.isoformat())
            current += timedelta(days=1)
            limit += 1

    return days


def load_blocked(accommodation):
    """Returns (manual_days, platform_days, database_failed, failed_ical_links)."""
    manual = set()
    platform = set()
    database_failed = False
    failed_links = 0

    try:
        manual = _cached_manual_blocked(accommodation)
    except Exception as error:
        remember_error(f"calendar ({accommodation})", error)
        database_failed = True

    for url in ical_urls(accommodation):
        try:
            platform |= _fetch_ical(url)
        except Exception as error:
            logger.warning("iCal failed: %s", error)
            failed_links += 1

    return manual, platform, database_failed, failed_links


def block_dates(accommodation, days):
    existing = _fetch_manual_fresh(accommodation)
    rows = [
        {"accommodation": accommodation, "blocked_date": day.isoformat()}
        for day in days
        if day.isoformat() not in existing
    ]

    if rows:
        supabase_admin.table("blocked_dates").insert(rows).execute()

    clear_calendar_cache()
    return len(rows)


def unblock_dates(accommodation, days):
    iso_days = [day.isoformat() for day in days]

    if iso_days:
        (
            supabase_admin.table("blocked_dates")
            .delete()
            .eq("accommodation", accommodation)
            .in_("blocked_date", iso_days)
            .execute()
        )

    clear_calendar_cache()
    return len(iso_days)


def _fetch_manual_fresh(accommodation):
    result = (
        supabase_admin.table("blocked_dates")
        .select("blocked_date")
        .eq("accommodation", accommodation)
        .execute()
    )
    return {str(item["blocked_date"]) for item in result.data}


def compress_ranges(iso_days):
    days = sorted(date.fromisoformat(item) for item in iso_days)
    ranges = []

    for day in days:
        if ranges and day - ranges[-1][1] == timedelta(days=1):
            ranges[-1][1] = day
        else:
            ranges.append([day, day])

    return ranges


# ==================================================
# CALENDAR DISPLAY — PUBLIC AND ADMIN
# ==================================================

def render_calendar(accommodation, public=True):
    manual, platform, database_failed, failed_links = load_blocked(accommodation)

    if database_failed:
        if public:
            st.warning(T["calendar_error"])
        else:
            st.error(st.session_state.get("last_error", T["calendar_error"]))
        return manual, platform

    if failed_links and not public:
        st.warning(f"iCal: {failed_links} link(s) could not be loaded.")

    today = date.today()
    prefix = "public" if public else "admin"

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
        selected_month = st.selectbox(
            T["month"],
            list(range(1, 13)),
            index=today.month - 1,
            format_func=lambda month: month_names[month - 1],
            key=f"{prefix}_month_{accommodation}"
        )

    with col2:
        selected_year = st.selectbox(
            T["year"],
            list(range(today.year, today.year + 4)),
            index=0,
            key=f"{prefix}_year_{accommodation}"
        )

    weekdays = (
        ["ორშ", "სამ", "ოთხ", "ხუთ", "პარ", "შაბ", "კვი"]
        if lang == "GE"
        else ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    )

    weeks = calendar.monthcalendar(selected_year, selected_month)

    html_calendar = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap');
    .vejini-calendar {
        display:grid;
        grid-template-columns:repeat(7,1fr);
        gap:6px;
        margin:10px 0;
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
    .vejini-platform {
        background:#E8C38A;
        color:#6B4A12;
        text-decoration:line-through;
    }
    .vejini-past { opacity:0.4; }
    .vejini-today { outline:2px solid #526457; outline-offset:-2px; font-weight:700; }
    .vejini-empty { background:transparent; }
    </style>
    <div class="vejini-calendar">
    """

    for day_name in weekdays:
        html_calendar += f'<div class="vejini-day vejini-weekday">{day_name}</div>'

    for week in weeks:
        for day_number in week:
            if day_number == 0:
                html_calendar += '<div class="vejini-day vejini-empty"></div>'
                continue

            current = date(selected_year, selected_month, day_number)
            iso = current.isoformat()
            classes = ["vejini-day"]

            if iso in manual:
                classes.append("vejini-blocked")
            elif iso in platform:
                classes.append("vejini-blocked" if public else "vejini-platform")

            if current < today:
                classes.append("vejini-past")
            elif current == today:
                classes.append("vejini-today")

            html_calendar += f'<div class="{" ".join(classes)}">{day_number}</div>'

    html_calendar += "</div>"

    components.html(
        html_calendar,
        height=30 + len(weeks) * 49 + 60,
        scrolling=False
    )

    legend = (
        f'<span>🟩 {T["available"]}</span>'
        f'<span>🟥 {T["unavailable"]}</span>'
    )

    if not public:
        legend += f'<span>🟧 {T["platform"]}</span>'

    st.markdown(
        f"""
        <div style="
            display:flex;
            gap:18px;
            justify-content:center;
            flex-wrap:wrap;
            font-size:13px;
            color:#526457;">
            {legend}
        </div>
        """,
        unsafe_allow_html=True
    )

    if public:
        st.caption(T["calendar_note"])

    return manual, platform


def show_public_calendar(accommodation):
    if not SUPABASE_READY:
        st.warning(T["supabase_missing"])
        return

    render_calendar(accommodation, public=True)


def selected_days(value):
    """Turns the date_input value into a list of dates, or None while a range is half-selected."""
    if isinstance(value, (tuple, list)):
        if len(value) == 2:
            start, end = value
        elif len(value) == 1:
            start = end = value[0]
        else:
            return None
    else:
        start = end = value

    if end < start:
        start, end = end, start

    if (end - start).days > 366:
        return None

    return [start + timedelta(days=offset) for offset in range((end - start).days + 1)]


def show_admin_calendar(accommodation, title):
    st.subheader(title)

    if not SUPABASE_READY:
        st.warning(T["supabase_missing"])
        return

    manual, platform = render_calendar(accommodation, public=False)

    if st.button(T["refresh_platforms"], key=f"refresh_ical_{accommodation}"):
        _fetch_ical.clear()
        clear_calendar_cache()
        st.rerun()

    st.divider()

    value = st.date_input(
        T["select_range"],
        value=(date.today(), date.today()),
        key=f"range_{accommodation}"
    )

    days = selected_days(value)

    if days:
        to_block = [day for day in days if day.isoformat() not in manual]
        to_unblock = [day for day in days if day.isoformat() in manual]

        col1, col2 = st.columns(2)

        with col1:
            if to_block and st.button(
                f"{T['block']} ({len(to_block)} {T['days']})",
                key=f"block_{accommodation}",
                use_container_width=True
            ):
                try:
                    count = block_dates(accommodation, to_block)
                    st.session_state["flash"] = (
                        "success",
                        f"{T['block']}: {count} {T['days']}"
                    )
                    st.rerun()
                except Exception as error:
                    st.error(str(error))

        with col2:
            if to_unblock and st.button(
                f"{T['unblock']} ({len(to_unblock)} {T['days']})",
                key=f"unblock_{accommodation}",
                use_container_width=True
            ):
                try:
                    count = unblock_dates(accommodation, to_unblock)
                    st.session_state["flash"] = (
                        "success",
                        f"{T['unblock']}: {count} {T['days']}"
                    )
                    st.rerun()
                except Exception as error:
                    st.error(str(error))

    today = date.today()
    ranges = compress_ranges(manual)
    upcoming = [item for item in ranges if item[1] >= today]
    past = [item for item in ranges if item[1] < today]

    if upcoming:
        st.write(T["blocked"] + ":")

        for start, end in upcoming:
            length = (end - start).days + 1
            label = start.isoformat() if length == 1 else f"{start.isoformat()} → {end.isoformat()}"
            st.write(f"🔴 {label} ({length} {T['days']})")

    if past:
        with st.expander(f"{T['past_blocked']} ({len(past)})"):
            for start, end in reversed(past):
                length = (end - start).days + 1
                label = start.isoformat() if length == 1 else f"{start.isoformat()} → {end.isoformat()}"
                st.write(f"{label} ({length} {T['days']})")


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

VILLA_BOOKING = "https://www.booking.com/hotel/ge/villa-vejini-mamkoda1.en-gb.html?aid=1263239"
VILLA_AIRBNB = "https://www.airbnb.com/rooms/878094584673757643"
CABIN_BOOKING = "https://www.booking.com/hotel/ge/villa-vejini-cabin-mamkoda1.en-gb.html?aid=1263239"
CABIN_AIRBNB = "https://www.airbnb.com/rooms/878994525346748095"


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
    try:
        faq = load_faq()["villa" if accommodation == "villa" else "cabin"][lang]
    except Exception as error:
        remember_error("faq.json", error)
        st.warning("FAQ is temporarily unavailable.")
        return

    answers = {question: answer for question, answer in faq}

    selected = st.selectbox(
        T["choose_question"],
        list(answers.keys()),
        index=None,
        placeholder=T["choose_question"],
        key=f"{accommodation}_chatbot_{lang}"
    )

    if selected:
        st.info(answers[selected])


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
            st.link_button(T["booking"], booking_url, use_container_width=True)

    with col3:
        if airbnb_url:
            st.link_button(T["airbnb"], airbnb_url, use_container_width=True)


def show_footer():
    st.divider()
    st.markdown(
        '<div class="footer-text">Villa Vejini</div>',
        unsafe_allow_html=True
    )


# ==================================================
# ADMIN AUTHENTICATION
# ==================================================

MAX_ATTEMPTS = 5
LOCK_SECONDS = 60


def admin_login():
    st.title(T["admin_panel"])

    if st.session_state.get("admin_logged_in", False):
        return True

    if time.time() < st.session_state.get("admin_locked_until", 0):
        st.error(T["locked"])
        return False

    with st.form("admin_login_form"):
        password = st.text_input(T["password"], type="password")
        submitted = st.form_submit_button(T["login"])

    if submitted:
        try:
            correct_password = st.secrets["admin"]["password"]
        except Exception:
            st.error("Admin password is not configured in Streamlit Secrets.")
            return False

        if hmac.compare_digest(password.encode(), str(correct_password).encode()):
            st.session_state["admin_attempts"] = 0
            st.session_state["admin_logged_in"] = True
            st.rerun()
        else:
            attempts = st.session_state.get("admin_attempts", 0) + 1
            st.session_state["admin_attempts"] = attempts
            time.sleep(1)

            if attempts >= MAX_ATTEMPTS:
                st.session_state["admin_attempts"] = 0
                st.session_state["admin_locked_until"] = time.time() + LOCK_SECONDS
                st.error(T["locked"])
            else:
                st.error(T["wrong_password"])

    return False


# ==================================================
# ADMIN: LOGO AND COVER
# ==================================================

def admin_site_photo_manager(image_name, title, storage_path, fmt):
    st.subheader(title)

    current_url = get_site_image(image_name)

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
                max_side = 2400 if image_name == "cover" else 600
                data, content_type = prepare_image(uploaded_file, fmt, max_side)
                upload_image(storage_path, data, content_type)
                clear_photo_cache()

                st.session_state["flash"] = (
                    "success",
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

    nonce_key = f"upload_nonce_{accommodation}"
    nonce = st.session_state.get(nonce_key, 0)

    uploaded_files = st.file_uploader(
        T["upload_hint"],
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key=f"upload_{accommodation}_{nonce}"
    )

    if st.button(T["upload"], key=f"upload_button_{accommodation}"):
        if not uploaded_files:
            st.warning(T["upload_hint"])
        else:
            try:
                with st.spinner("..."):
                    current = [
                        photo["name"]
                        for photo in get_photos(accommodation, fresh=True)
                    ]
                    # Give legacy files a numeric prefix so new photos land at the end.
                    renumber_photos(accommodation, current)

                    for index, uploaded_file in enumerate(uploaded_files):
                        data, content_type = prepare_image(uploaded_file, "WEBP", 1920)
                        filename = f"{len(current) + index:03d}_{uuid.uuid4().hex}.webp"
                        upload_image(f"{accommodation}/{filename}", data, content_type)

                clear_photo_cache()
                st.session_state[nonce_key] = nonce + 1
                st.session_state["flash"] = (
                    "success",
                    "ფოტოები აიტვირთა."
                    if lang == "GE"
                    else "Photos uploaded successfully."
                )
                st.rerun()

            except Exception as error:
                st.error(f"Upload failed: {error}")

    photos = get_photos(accommodation, fresh=True)

    if not photos:
        st.info(T["no_photos"])
        return

    st.write(
        "ატვირთული ფოტოები (პირველი ფოტო გამოჩნდება მთავარ გვერდზე):"
        if lang == "GE"
        else "Uploaded photos (the first one appears on the home page):"
    )

    pending_key = f"pending_delete_{accommodation}"

    for start in range(0, len(photos), 3):
        cols = st.columns(3, gap="medium")

        for col, photo in zip(cols, photos[start:start + 3]):
            with col:
                st.image(photo["url"], use_container_width=True)

                name = photo["name"]
                first, left, right, remove = st.columns(4)

                if first.button("★", key=f"first_{accommodation}_{name}", help=T["move_first"]):
                    move_photo(accommodation, name, "first")
                    st.rerun()

                if left.button("←", key=f"left_{accommodation}_{name}", help=T["move_left"]):
                    move_photo(accommodation, name, "left")
                    st.rerun()

                if right.button("→", key=f"right_{accommodation}_{name}", help=T["move_right"]):
                    move_photo(accommodation, name, "right")
                    st.rerun()

                if remove.button("🗑", key=f"delete_{accommodation}_{name}", help=T["delete"]):
                    st.session_state[pending_key] = name
                    st.rerun()

                if st.session_state.get(pending_key) == name:
                    ok_col, cancel_col = st.columns(2)

                    if ok_col.button(T["confirm_delete"], key=f"confirm_{accommodation}_{name}"):
                        try:
                            supabase_admin.storage.from_(BUCKET).remove([photo["path"]])
                            st.session_state.pop(pending_key, None)
                            clear_photo_cache()
                            st.session_state["flash"] = (
                                "success",
                                "ფოტო წაიშალა."
                                if lang == "GE"
                                else "Photo deleted."
                            )
                            st.rerun()
                        except Exception as error:
                            st.error(f"Delete failed: {error}")

                    if cancel_col.button(T["cancel"], key=f"cancel_{accommodation}_{name}"):
                        st.session_state.pop(pending_key, None)
                        st.rerun()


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


# ==================================================
# VILLA PAGE
# ==================================================

elif page == "villa":

    back_button()

    page_title(T["villa"] + " Vejini")

    section_title(T["gallery"])
    show_gallery("villa")

    section_title(T["villa_calendar"])
    show_public_calendar("villa")

    section_title(T["faq"])
    show_chatbot("villa")

    section_title(T["reservation"])
    show_reservations("Villa", VILLA_BOOKING, VILLA_AIRBNB)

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
    show_public_calendar("cottage")

    section_title(T["faq"])
    show_chatbot("cottage")

    section_title(T["reservation"])
    show_reservations("Wood Cabin", CABIN_BOOKING, CABIN_AIRBNB)

    show_footer()


# ==================================================
# ADMIN PAGE  (open it with ?page=admin — there is no public button)
# ==================================================

elif page == "admin":

    back_button()

    if not SUPABASE_READY:
        st.error(T["supabase_missing"])

    elif admin_login():

        flash = st.session_state.pop("flash", None)

        if flash:
            getattr(st, flash[0])(flash[1])

        st.success(
            "ადმინისტრატორის რეჟიმი აქტიურია."
            if lang == "GE"
            else "Administrator mode is active."
        )

        if st.session_state.get("last_error"):
            st.caption(f"Last error: {st.session_state['last_error']}")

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
            SITE_IMAGES["logo"],
            "PNG"
        )

        st.divider()

        admin_site_photo_manager(
            "cover",
            "მთავარი გარეკანის ფოტო"
            if lang == "GE"
            else "Main Cover Photo",
            SITE_IMAGES["cover"],
            "JPEG"
        )

        st.divider()

        st.header(
            "გალერეების მართვა"
            if lang == "GE"
            else "Gallery Management"
        )

        villa_tab, cottage_tab = st.tabs([T["villa"], T["cottage"]])

        with villa_tab:
            admin_gallery_manager("villa", T["villa"] + " — " + T["gallery"])

        with cottage_tab:
            admin_gallery_manager("cottage", T["cottage"] + " — " + T["gallery"])

        st.divider()

        st.header(
            "კალენდრების მართვა"
            if lang == "GE"
            else "Calendar Management"
        )

        villa_calendar_tab, cottage_calendar_tab = st.tabs([T["villa"], T["cottage"]])

        with villa_calendar_tab:
            show_admin_calendar("villa", T["villa_calendar"])

        with cottage_calendar_tab:
            show_admin_calendar("cottage", T["cottage_calendar"])

        show_footer()
