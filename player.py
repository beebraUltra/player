import html
import json
import math
import random
import re
import sys
import threading
import time
import urllib.request
import urllib.error
from bisect import bisect_right
from pathlib import Path
from urllib.parse import quote

import numpy as np
import lyricsgenius
from mutagen import File as MutagenFile
from PyQt6.QtCore import (
    Qt, QEvent, QSettings, QThread, QTimer, QUrl, pyqtSignal, QRectF, QPointF,
    QByteArray, QObject,
)
from PyQt6.QtGui import (
    QColor, QIcon, QImage, QPixmap, QPainter, QPainterPath, QKeySequence, QShortcut,
    QLinearGradient, QPen, QFont,
)
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtMultimediaWidgets import QVideoWidget
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QSlider,
    QSpinBox,
    QSplitter,
    QStackedWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

# --- Иконки ---
PLAY_ICON = "▶"
PAUSE_ICON = "▮▮"
PREV_ICON = "◂◂"
NEXT_ICON = "▸▸"
SETTINGS_ICON = "⛭"
MINI_ICON = "▣"
FULLSCREEN_ICON = "⛶"
MINIMIZE_ICON = "—"
CLOSE_ICON = "✕"
SHUFFLE_ICON = "⟷"
VIDEO_ICON = "▷"
MUSIC_ICON = "♪"
MENU_ICON = "⋮"
HELP_ICON = "?"

AUDIO_EXTENSIONS = {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma"}
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mkv", ".mov", ".webm", ".wmv", ".flv", ".m4v", ".mpg", ".mpeg"}
ALL_MEDIA_EXTENSIONS = AUDIO_EXTENSIONS | VIDEO_EXTENSIONS

AVAILABLE_FONTS = [
    "", "Segoe UI", "Arial", "Tahoma", "Verdana", "Calibri",
    "Times New Roman", "Consolas", "Courier New", "Lucida Console", "Fixedsys",
]

FONT_STYLES = ["normal", "bold", "italic", "bold_italic"]

# --- Локализация ---
TRANSLATIONS = {
    "ru": {
        "app_title": "Аудио/Видео плеер",
        "title_bar": "Плеер",
        "add_files_btn": "Добавить ▾",
        "menu_add_files": "Файлы (аудио/видео)",
        "menu_add_folder": "Папку",
        "prev_btn": "◂◂", "play_btn": "▶", "pause_btn": "▮▮", "next_btn": "▸▸",
        "back_10s": "−10с", "forward_10s": "+10с",
        "shuffle_btn": "⟷ Перемешать",
        "volume_label": "Громкость", "speed_label": "Скорость:",
        "track_placeholder": "Добавьте аудио или видео файлы",
        "search_placeholder": "Исполнитель - Название",
        "auto_search_cb": "Авто", "search_btn": "Найти текст",
        "caption_default": "Текст песни появится здесь",
        "caption_loaded": "Текст песни загружен.",
        "caption_no_token": "Токен Genius не задан. Текст не загружен.",
        "caption_manual": "Введите запрос и нажмите «Найти текст».",
        "caption_displayed": "Текст песни отображён ниже",
        "status_error_play": "Ошибка воспроизведения:\n{}",
        "status_error_seek": "Перемотка недоступна: {}",
        "status_capture_err": "Визуализатор недоступен: {}",
        "status_genius_found": "Успешно! Текст загружен.",
        "status_genius_exists": "Текст уже найден.",
        "status_genius_wait": "Дождитесь завершения текущего процесса.",
        "status_genius_token": "Введите Genius API Token в Настройках!",
        "status_genius_query": "Введите поисковый запрос.",
        "status_select_file": "Сначала выберите аудиофайл.",
        "status_select_video": "Сначала выберите видеофайл.",
        "status_not_video": "Текущий файл не является видео.",
        "status_shuffle_empty": "Нечего перемешивать.",
        "status_folder_empty": "В папке не найдено медиафайлов.",
        "status_folder_found": "Найдено: {} аудио, {} видео",
        "status_added": "Добавлено: {}",
        "status_rejected": "Пропущены:\n{}",
        "status_lyrics_searching": "Поиск текста в Genius: {}",
        "status_lyrics_error": "Ошибка Genius API:\n{}",
        "status_video_codec": "Не удалось воспроизвести файл (кодек не поддерживается).",
        "status_cover_local": "Обложка найдена в метаданных файла.",
        "status_cover_online": "Обложка загружена из iTunes: {}",
        "dialog_settings_title": "Персонализация",
        "dialog_theme": "Тема:",
        "dialog_font_size": "Размер шрифта:",
        "dialog_font_family": "Семейство шрифтов:",
        "dialog_font_style": "Стиль шрифта:",
        "dialog_viz_mode": "Стиль визуализатора:",
        "dialog_accent_color": "Цвет акцента:",
        "dialog_genius_token": "Genius API Token:",
        "dialog_language": "Язык интерфейса:",
        "dialog_enable_lyrics": "Поиск текста песен:",
        "dialog_covers_mode": "Обложки альбомов:",
        "covers_off": "Выключено",
        "covers_local": "Из файлов",
        "covers_local_online": "Из файлов и интернета",
        "viz_bars": "Столбики", "viz_circle": "Круговой", "viz_wave": "Волновой",
        "theme_dark": "Тёмная", "theme_light": "Светлая",
        "lang_ru": "Русский", "lang_en": "English", "lang_tr": "Türkçe", "lang_fa": "فارسی",
        "font_default": "По умолчанию",
        "font_style_normal": "Обычный", "font_style_bold": "Жирный",
        "font_style_italic": "Курсив", "font_style_bold_italic": "Жирный курсив",
        "tooltip_fullscreen": "Полный экран (F11)",
        "tooltip_shuffle": "Перемешать плейлист",
        "tooltip_settings": "Настройки",
        "tooltip_mini_player": "Мини-плеер",
        "tooltip_menu": "Меню",
        "menu_help": "Руководство",
        "dialog_help_title": "Руководство пользователя",
        "file_dialog_title": "Выберите аудио или видео файлы",
        "folder_dialog_title": "Выберите папку с медиафайлами",
        "filter_media": "Медиафайлы ({})",
        "filter_all": "Все файлы (*)",
    },
    "en": {
        "app_title": "Audio/Video Player",
        "title_bar": "Player",
        "add_files_btn": "Add ▾",
        "menu_add_files": "Files (audio/video)", "menu_add_folder": "Folder",
        "prev_btn": "◂◂", "play_btn": "▶", "pause_btn": "▮▮", "next_btn": "▸▸",
        "back_10s": "-10s", "forward_10s": "+10s",
        "shuffle_btn": "⟷ Shuffle",
        "volume_label": "Volume", "speed_label": "Speed:",
        "track_placeholder": "Add audio or video files",
        "search_placeholder": "Artist - Title",
        "auto_search_cb": "Auto", "search_btn": "Find lyrics",
        "caption_default": "Song lyrics will appear here",
        "caption_loaded": "Lyrics loaded.",
        "caption_no_token": "Genius token not set.",
        "caption_manual": "Enter query and press 'Find lyrics'.",
        "caption_displayed": "Lyrics displayed below",
        "status_error_play": "Playback error:\n{}",
        "status_error_seek": "Seek unavailable: {}",
        "status_capture_err": "Visualizer unavailable: {}",
        "status_genius_found": "Success! Lyrics loaded.",
        "status_genius_exists": "Lyrics already found.",
        "status_genius_wait": "Please wait.",
        "status_genius_token": "Enter Genius API Token in Settings!",
        "status_genius_query": "Enter search query.",
        "status_select_file": "Select an audio file first.",
        "status_select_video": "Select a video file first.",
        "status_not_video": "Current file is not a video.",
        "status_shuffle_empty": "Nothing to shuffle.",
        "status_folder_empty": "No media files found in folder.",
        "status_folder_found": "Found: {} audio, {} video",
        "status_added": "Added: {}",
        "status_rejected": "Skipped:\n{}",
        "status_lyrics_searching": "Searching Genius: {}",
        "status_lyrics_error": "Genius API Error:\n{}",
        "status_video_codec": "Failed to play file (codec not supported).",
        "status_cover_local": "Cover found in file metadata.",
        "status_cover_online": "Cover loaded from iTunes: {}",
        "dialog_settings_title": "Personalization",
        "dialog_theme": "Theme:", "dialog_font_size": "Font size:",
        "dialog_font_family": "Font family:", "dialog_font_style": "Font style:",
        "dialog_viz_mode": "Visualizer style:", "dialog_accent_color": "Accent color:",
        "dialog_genius_token": "Genius API Token:", "dialog_language": "Interface language:",
        "dialog_enable_lyrics": "Lyrics search:",
        "dialog_covers_mode": "Album covers:",
        "covers_off": "Disabled",
        "covers_local": "From files",
        "covers_local_online": "From files and internet",
        "viz_bars": "Bars", "viz_circle": "Circle", "viz_wave": "Wave",
        "theme_dark": "Dark", "theme_light": "Light",
        "lang_ru": "Русский", "lang_en": "English", "lang_tr": "Türkçe", "lang_fa": "فارسی",
        "font_default": "Default",
        "font_style_normal": "Normal", "font_style_bold": "Bold",
        "font_style_italic": "Italic", "font_style_bold_italic": "Bold Italic",
        "tooltip_fullscreen": "Fullscreen (F11)",
        "tooltip_shuffle": "Shuffle playlist",
        "tooltip_settings": "Settings",
        "tooltip_mini_player": "Mini-player",
        "tooltip_menu": "Menu",
        "menu_help": "User Guide",
        "dialog_help_title": "User Guide",
        "file_dialog_title": "Select audio or video files",
        "folder_dialog_title": "Select folder with media files",
        "filter_media": "Media files ({})", "filter_all": "All files (*)",
    },
    "tr": {
        "app_title": "Ses/Video Oynatıcı", "title_bar": "Oynatıcı",
        "add_files_btn": "Ekle ▾", "menu_add_files": "Dosyalar (ses/video)", "menu_add_folder": "Klasör",
        "prev_btn": "◂◂", "play_btn": "▶", "pause_btn": "▮▮", "next_btn": "▸▸",
        "back_10s": "-10sn", "forward_10s": "+10sn",
        "shuffle_btn": "⟷ Karıştır",
        "volume_label": "Ses", "speed_label": "Hız:",
        "track_placeholder": "Ses veya video dosyaları ekleyin",
        "search_placeholder": "Sanatçı - Başlık",
        "auto_search_cb": "Otomatik", "search_btn": "Şarkı sözü bul",
        "caption_default": "Şarkı sözleri burada görünecek",
        "caption_loaded": "Şarkı sözleri yüklendi.",
        "caption_no_token": "Genius belirteci ayarlanmadı.",
        "caption_manual": "Sorgu girin.",
        "caption_displayed": "Şarkı sözleri aşağıda gösteriliyor",
        "status_error_play": "Oynatma hatası:\n{}", "status_error_seek": "Arama kullanılamıyor: {}",
        "status_capture_err": "Görselleştirici kullanılamıyor: {}",
        "status_genius_found": "Başarılı!", "status_genius_exists": "Zaten bulundu.",
        "status_genius_wait": "Lütfen bekleyin.", "status_genius_token": "Genius Token girin!",
        "status_genius_query": "Sorgu girin.", "status_select_file": "Önce bir ses dosyası seçin.",
        "status_select_video": "Önce bir video dosyası seçin.",
        "status_not_video": "Mevcut dosya video değil.", "status_shuffle_empty": "Karıştırılacak bir şey yok.",
        "status_folder_empty": "Medya dosyası yok.", "status_folder_found": "Bulundu: {} ses, {} video",
        "status_added": "Eklendi: {}", "status_rejected": "Atlandı:\n{}",
        "status_lyrics_searching": "Genius'ta aranıyor: {}", "status_lyrics_error": "Genius API Hatası:\n{}",
        "status_video_codec": "Oynatılamadı.",
        "status_cover_local": "Kapak dosya metadata'sında bulundu.",
        "status_cover_online": "Kapak iTunes'tan yüklendi: {}",
        "dialog_settings_title": "Kişiselleştirme",
        "dialog_theme": "Tema:", "dialog_font_size": "Yazı tipi boyutu:",
        "dialog_font_family": "Yazı tipi ailesi:", "dialog_font_style": "Yazı tipi stili:",
        "dialog_viz_mode": "Görselleştirici stili:", "dialog_accent_color": "Vurgu rengi:",
        "dialog_genius_token": "Genius API:", "dialog_language": "Arayüz dili:",
        "dialog_enable_lyrics": "Şarkı sözü araması:",
        "dialog_covers_mode": "Albüm kapakları:",
        "covers_off": "Devre dışı",
        "covers_local": "Dosyalardan",
        "covers_local_online": "Dosyalardan ve internetten",
        "viz_bars": "Çubuklar", "viz_circle": "Daire", "viz_wave": "Dalga",
        "theme_dark": "Koyu", "theme_light": "Açık",
        "lang_ru": "Русский", "lang_en": "English", "lang_tr": "Türkçe", "lang_fa": "فارسی",
        "font_default": "Varsayılan",
        "font_style_normal": "Normal", "font_style_bold": "Kalın",
        "font_style_italic": "İtalik", "font_style_bold_italic": "Kalın İtalik",
        "tooltip_fullscreen": "Tam ekran", "tooltip_shuffle": "Karıştır",
        "tooltip_settings": "Ayarlar",
        "tooltip_mini_player": "Mini oynatıcı",
        "tooltip_menu": "Menü",
        "menu_help": "Kullanıcı Kılavuzu",
        "dialog_help_title": "Kullanıcı Kılavuzu",
        "file_dialog_title": "Dosyaları seçin", "folder_dialog_title": "Klasörü seçin",
        "filter_media": "Medya dosyaları ({})", "filter_all": "Tüm dosyalar (*)",
    },
    "fa": {
        "app_title": "پخش‌کننده صوت/تصویر", "title_bar": "پخش‌کننده",
        "add_files_btn": "افزودن ▾", "menu_add_files": "فایل‌ها (صوت/تصویر)", "menu_add_folder": "پوشه",
        "prev_btn": "◂◂", "play_btn": "▶", "pause_btn": "▮▮", "next_btn": "▸▸",
        "back_10s": "-۱۰ث", "forward_10s": "+۱۰ث",
        "shuffle_btn": "⟷ درهم‌ریختن",
        "volume_label": "صدا", "speed_label": "سرعت:",
        "track_placeholder": "فایل‌های صوتی یا تصویری اضافه کنید",
        "search_placeholder": "هنرمند - عنوان",
        "auto_search_cb": "خودکار", "search_btn": "یافتن متن ترانه",
        "caption_default": "متن ترانه اینجا نمایش داده می‌شود",
        "caption_loaded": "متن ترانه بارگذاری شد.",
        "caption_no_token": "توکن Genius تنظیم نشده.",
        "caption_manual": "جستجو را وارد کنید.",
        "caption_displayed": "متن ترانه در زیر نمایش داده می‌شود",
        "status_error_play": "خطای پخش:\n{}", "status_error_seek": "جابه‌جایی ناموفق: {}",
        "status_capture_err": "نمایشگر در دسترس نیست: {}",
        "status_genius_found": "موفق!", "status_genius_exists": "قبلاً یافت شده.",
        "status_genius_wait": "لطفاً صبر کنید.", "status_genius_token": "توکن Genius را وارد کنید!",
        "status_genius_query": "جستجو را وارد کنید.", "status_select_file": "ابتدا یک فایل صوتی انتخاب کنید.",
        "status_select_video": "ابتدا یک فایل تصویری انتخاب کنید.",
        "status_not_video": "فایل فعلی ویدیو نیست.", "status_shuffle_empty": "چیزی برای درهم‌ریختن نیست.",
        "status_folder_empty": "هیچ فایل رسانه‌ای یافت نشد.", "status_folder_found": "یافت شد: {} صوت، {} تصویر",
        "status_added": "اضافه شد: {}", "status_rejected": "رد شد:\n{}",
        "status_lyrics_searching": "جستجو در Genius: {}", "status_lyrics_error": "خطای Genius API:\n{}",
        "status_video_codec": "پخش ناموفق بود.",
        "status_cover_local": "جلد در متاداده فایل یافت شد.",
        "status_cover_online": "جلد از iTunes بارگذاری شد: {}",
        "dialog_settings_title": "شخصی‌سازی",
        "dialog_theme": "پوسته:", "dialog_font_size": "اندازه قلم:",
        "dialog_font_family": "خانواده قلم:", "dialog_font_style": "سبک قلم:",
        "dialog_viz_mode": "سبک نمایشگر:", "dialog_accent_color": "رنگ تأکیدی:",
        "dialog_genius_token": "توکن Genius API:", "dialog_language": "زبان رابط:",
        "dialog_enable_lyrics": "جستجوی متن ترانه:",
        "dialog_covers_mode": "جلد آلبوم‌ها:",
        "covers_off": "غیرفعال",
        "covers_local": "از فایل‌ها",
        "covers_local_online": "از فایل‌ها و اینترنت",
        "viz_bars": "میله‌ها", "viz_circle": "دایره", "viz_wave": "موج",
        "theme_dark": "تیره", "theme_light": "روشن",
        "lang_ru": "Русский", "lang_en": "English", "lang_tr": "Türkçe", "lang_fa": "فارسی",
        "font_default": "پیش‌فرض",
        "font_style_normal": "معمولی", "font_style_bold": "پررنگ",
        "font_style_italic": "کج", "font_style_bold_italic": "پررنگ کج",
        "tooltip_fullscreen": "تمام صفحه", "tooltip_shuffle": "درهم‌ریختن فهرست پخش",
        "tooltip_settings": "تنظیمات",
        "tooltip_mini_player": "پخش‌کننده کوچک",
        "tooltip_menu": "منو",
        "menu_help": "راهنمای کاربر",
        "dialog_help_title": "راهنمای کاربر",
        "file_dialog_title": "فایل‌های صوتی یا تصویری را انتخاب کنید",
        "folder_dialog_title": "پوشه حاوی فایل‌های رسانه‌ای را انتخاب کنید",
        "filter_media": "فایل‌های رسانه‌ای ({})", "filter_all": "همه فایل‌ها (*)",
    }
}

# --- Содержимое руководства на всех языках ---
HELP_CONTENT = {
    "ru": """
<h2>Добро пожаловать в Аудио/Видео плеер</h2>

<h3>▶ Воспроизведение</h3>
<ul>
<li><b>Play/Pause</b> — центральная кнопка с символом ▶ или ▮▮</li>
<li><b>Предыдущий/Следующий трек</b> — кнопки ◂◂ и ▸▸</li>
<li><b>Перемотка на 10 секунд</b> — кнопки −10с и +10с</li>
<li><b>Точная перемотка</b> — перетаскивайте ползунок позиции</li>
<li><b>Скорость воспроизведения</b> — выпадающий список рядом с громкостью (от 0.5x до 2.0x)</li>
</ul>

<h3>➕ Добавление файлов</h3>
<ul>
<li>Нажмите <b>«Добавить ▾»</b> и выберите «Файлы» или «Папку»</li>
<li>Поддерживаемые аудио: MP3, WAV, OGG, FLAC, M4A, AAC, WMA</li>
<li>Поддерживаемые видео: MP4, AVI, MKV, MOV, WEBM, WMV, FLV, M4V, MPG, MPEG</li>
<li>Можно перетащить файлы или папки прямо в окно плеера</li>
</ul>

<h3>⟷ Перемешивание</h3>
<p>Кнопка «⟷ Перемешать» случайным образом меняет порядок треков в плейлисте.</p>

<h3>⛭ Настройки (персонализация)</h3>
<ul>
<li><b>Язык интерфейса</b> — русский, английский, турецкий, персидский</li>
<li><b>Тема</b> — тёмная или светлая</li>
<li><b>Размер и стиль шрифта</b> — от 10 до 22 px, обычный/жирный/курсив</li>
<li><b>Семейство шрифтов</b> — включая ретро-шрифты (Courier New, Fixedsys)</li>
<li><b>Стиль визуализатора</b> — столбики, круговой, волновой</li>
<li><b>Цвет акцента</b> — любой цвет через палитру</li>
<li><b>Поиск текста песен</b> — включить/выключить блок с текстом</li>
<li><b>Обложки альбомов</b> — выкл / из файлов / из файлов и интернета (iTunes API)</li>
<li><b>Genius API Token</b> — для поиска текстов песен</li>
</ul>

<h3>▣ Мини-плеер</h3>
<ul>
<li><b>Для аудио</b> — открывает полупрозрачный визуализатор внизу экрана. Клики проходят сквозь него</li>
<li><b>Для видео</b> — открывает компактное окно с видео, основное окно скрывается</li>
<li>Повторное нажатие на кнопку мини-плеера закрывает его</li>
</ul>

<h3>🎵 Поиск текста песен</h3>
<ul>
<li>Введите «Исполнитель - Название» в поле поиска</li>
<li>Нажмите «Найти текст» или Enter</li>
<li>При включённом «Авто» текст ищется автоматически при запуске песни</li>
<li>Требуется токен Genius API (бесплатно на genius.com/api)</li>
</ul>

<h3>⌨ Горячие клавиши</h3>
<ul>
<li><b>F11</b> — полный экран</li>
<li><b>Esc</b> — выйти из полного экрана</li>
<li><b>F1</b> — открыть это руководство</li>
</ul>

<h3>💡 Советы</h3>
<ul>
<li>Двойной клик по треку в плейлисте — запуск воспроизведения</li>
<li>Если в папке есть и аудио, и видео — добавятся все поддерживаемые файлы</li>
<li>Визуализатор работает постоянно, реагируя на любые звуки системы</li>
<li>Обложки кэшируются — при повторном воспроизведении загружаются мгновенно</li>
</ul>
""",
    "en": """
<h2>Welcome to Audio/Video Player</h2>

<h3>▶ Playback</h3>
<ul>
<li><b>Play/Pause</b> — central button with ▶ or ▮▮</li>
<li><b>Previous/Next track</b> — ◂◂ and ▸▸ buttons</li>
<li><b>Skip 10 seconds</b> — −10s and +10s buttons</li>
<li><b>Precise seek</b> — drag the position slider</li>
<li><b>Playback speed</b> — dropdown next to volume (0.5x to 2.0x)</li>
</ul>

<h3>➕ Adding files</h3>
<ul>
<li>Click <b>"Add ▾"</b> and choose "Files" or "Folder"</li>
<li>Supported audio: MP3, WAV, OGG, FLAC, M4A, AAC, WMA</li>
<li>Supported video: MP4, AVI, MKV, MOV, WEBM, WMV, FLV, M4V, MPG, MPEG</li>
<li>You can drag and drop files or folders directly into the player window</li>
</ul>

<h3>⟷ Shuffle</h3>
<p>The "⟷ Shuffle" button randomly reorders tracks in the playlist.</p>

<h3>⛭ Settings (personalization)</h3>
<ul>
<li><b>Interface language</b> — Russian, English, Turkish, Persian</li>
<li><b>Theme</b> — dark or light</li>
<li><b>Font size and style</b> — 10 to 22 px, normal/bold/italic</li>
<li><b>Font family</b> — including retro fonts (Courier New, Fixedsys)</li>
<li><b>Visualizer style</b> — bars, circle, wave</li>
<li><b>Accent color</b> — any color via palette</li>
<li><b>Lyrics search</b> — enable/disable lyrics panel</li>
<li><b>Album covers</b> — off / from files / from files and internet (iTunes API)</li>
<li><b>Genius API Token</b> — for lyrics search</li>
</ul>

<h3>▣ Mini-player</h3>
<ul>
<li><b>For audio</b> — opens a transparent visualizer at the bottom of the screen. Clicks pass through it</li>
<li><b>For video</b> — opens a compact video window, main window hides</li>
<li>Pressing the mini-player button again closes it</li>
</ul>

<h3>🎵 Lyrics search</h3>
<ul>
<li>Enter "Artist - Title" in the search field</li>
<li>Press "Find lyrics" or Enter</li>
<li>With "Auto" enabled, lyrics are searched automatically when a song starts</li>
<li>Requires Genius API token (free at genius.com/api)</li>
</ul>

<h3>⌨ Hotkeys</h3>
<ul>
<li><b>F11</b> — fullscreen</li>
<li><b>Esc</b> — exit fullscreen</li>
<li><b>F1</b> — open this guide</li>
</ul>

<h3>💡 Tips</h3>
<ul>
<li>Double-click a track in the playlist to play it</li>
<li>If a folder contains both audio and video — all supported files will be added</li>
<li>The visualizer runs constantly, reacting to any system sounds</li>
<li>Covers are cached — they load instantly on repeat playback</li>
</ul>
""",
    "tr": """
<h2>Ses/Video Oynatıcı'ya Hoş Geldiniz</h2>

<h3>▶ Oynatma</h3>
<ul>
<li><b>Oynat/Duraklat</b> — ▶ veya ▮▮ simgeli orta düğme</li>
<li><b>Önceki/Sonraki parça</b> — ◂◂ ve ▸▸ düğmeleri</li>
<li><b>10 saniye atla</b> — −10sn ve +10sn düğmeleri</li>
<li><b>Hassas arama</b> — konum kaydırıcısını sürükleyin</li>
<li><b>Oynatma hızı</b> — ses seviyesinin yanındaki açılır liste (0.5x - 2.0x)</li>
</ul>

<h3>➕ Dosya ekleme</h3>
<ul>
<li><b>"Ekle ▾"</b> düğmesine tıklayın ve "Dosyalar" veya "Klasör" seçin</li>
<li>Desteklenen ses: MP3, WAV, OGG, FLAC, M4A, AAC, WMA</li>
<li>Desteklenen video: MP4, AVI, MKV, MOV, WEBM, WMV, FLV, M4V, MPG, MPEG</li>
<li>Dosyaları veya klasörleri doğrudan oynatıcı penceresine sürükleyip bırakabilirsiniz</li>
</ul>

<h3>⟷ Karıştır</h3>
<p>"⟷ Karıştır" düğmesi oynatma listesindeki parçaları rastgele yeniden sıralar.</p>

<h3>⛭ Ayarlar</h3>
<ul>
<li><b>Arayüz dili</b> — Rusça, İngilizce, Türkçe, Farsça</li>
<li><b>Tema</b> — koyu veya açık</li>
<li><b>Yazı tipi boyutu ve stili</b> — 10-22 px, normal/kalın/italik</li>
<li><b>Yazı tipi ailesi</b> — retro yazı tipleri dahil (Courier New, Fixedsys)</li>
<li><b>Görselleştirici stili</b> — çubuklar, daire, dalga</li>
<li><b>Vurgu rengi</b> — palet ile herhangi bir renk</li>
<li><b>Şarkı sözü araması</b> — şarkı sözü panelini etkinleştir/devre dışı bırak</li>
<li><b>Albüm kapakları</b> — kapalı / dosyalardan / dosyalardan ve internetten (iTunes API)</li>
<li><b>Genius API Token</b> — şarkı sözü araması için</li>
</ul>

<h3>▣ Mini oynatıcı</h3>
<ul>
<li><b>Ses için</b> — ekranın altında şeffaf bir görselleştirici açar</li>
<li><b>Video için</b> — kompakt bir video penceresi açar, ana pencere gizlenir</li>
<li>Mini oynatıcı düğmesine tekrar basmak onu kapatır</li>
</ul>

<h3>⌨ Kısayol tuşları</h3>
<ul>
<li><b>F11</b> — tam ekran</li>
<li><b>Esc</b> — tam ekrandan çık</li>
<li><b>F1</b> — bu kılavuzu aç</li>
</ul>
""",
    "fa": """
<h2>به پخش‌کننده صوت/تصویر خوش آمدید</h2>

<h3>▶ پخش</h3>
<ul>
<li><b>پخش/مکث</b> — دکمه مرکزی با نماد ▶ یا ▮▮</li>
<li><b>قطعه قبلی/بعدی</b> — دکمه‌های ◂◂ و ▸▸</li>
<li><b>پرش ۱۰ ثانیه</b> — دکمه‌های −۱۰ث و +۱۰ث</li>
<li><b>جابه‌جایی دقیق</b> — لغزنده موقعیت را بکشید</li>
<li><b>سرعت پخش</b> — فهرست کشویی کنار صدا (۰.۵x تا ۲.۰x)</li>
</ul>

<h3>➕ افزودن فایل</h3>
<ul>
<li>روی <b>"افزودن ▾"</b> کلیک کنید و "فایل‌ها" یا "پوشه" را انتخاب کنید</li>
<li>صوت پشتیبانی شده: MP3, WAV, OGG, FLAC, M4A, AAC, WMA</li>
<li>تصویر پشتیبانی شده: MP4, AVI, MKV, MOV, WEBM, WMV, FLV, M4V, MPG, MPEG</li>
<li>می‌توانید فایل‌ها یا پوشه‌ها را مستقیماً به پنجره پخش‌کننده بکشید و رها کنید</li>
</ul>

<h3>⟷ درهم‌ریختن</h3>
<p>دکمه "⟷ درهم‌ریختن" ترتیب قطعات را در فهرست پخش به صورت تصادفی تغییر می‌دهد.</p>

<h3>⛭ تنظیمات</h3>
<ul>
<li><b>زبان رابط</b> — روسی، انگلیسی، ترکی، فارسی</li>
<li><b>پوسته</b> — تیره یا روشن</li>
<li><b>اندازه و سبک قلم</b> — ۱۰ تا ۲۲ پیکسل، معمولی/پررنگ/کج</li>
<li><b>خانواده قلم</b> — شامل قلم‌های رترو (Courier New, Fixedsys)</li>
<li><b>سبک نمایشگر</b> — میله‌ها، دایره، موج</li>
<li><b>رنگ تأکیدی</b> — هر رنگی از طریق پالت</li>
<li><b>جستجوی متن ترانه</b> — فعال/غیرفعال کردن پنل متن</li>
<li><b>جلد آلبوم‌ها</b> — خاموش / از فایل‌ها / از فایل‌ها و اینترنت (iTunes API)</li>
<li><b>توکن Genius API</b> — برای جستجوی متن ترانه</li>
</ul>

<h3>▣ پخش‌کننده کوچک</h3>
<ul>
<li><b>برای صوت</b> — یک نمایشگر شفاف در پایین صفحه باز می‌کند</li>
<li><b>برای تصویر</b> — یک پنجره ویدیوی فشرده باز می‌کند، پنجره اصلی پنهان می‌شود</li>
<li>فشار دادن مجدد دکمه پخش‌کننده کوچک آن را می‌بندد</li>
</ul>

<h3>⌨ کلیدهای میانبر</h3>
<ul>
<li><b>F11</b> — تمام صفحه</li>
<li><b>Esc</b> — خروج از تمام صفحه</li>
<li><b>F1</b> — باز کردن این راهنما</li>
</ul>
""",
}

RTL_LANGUAGES = {"fa"}


def _get_tag(audio, key):
    try:
        if not hasattr(audio, 'get'):
            return ""
        v = audio.get(key)
        if not v:
            return ""
        if isinstance(v, (list, tuple)):
            return str(v[0])
        return str(v)
    except Exception:
        return ""


def get_track_metadata(path):
    artist = title = album = ""
    stem = Path(path).stem
    try:
        audio = MutagenFile(path)
        if audio is not None:
            artist = (_get_tag(audio, 'artist') or _get_tag(audio, 'ARTIST') or
                      _get_tag(audio, 'TPE1') or _get_tag(audio, 'aART'))
            title = (_get_tag(audio, 'title') or _get_tag(audio, 'TITLE') or
                     _get_tag(audio, 'TIT2'))
            album = (_get_tag(audio, 'album') or _get_tag(audio, 'ALBUM') or
                     _get_tag(audio, 'TALB'))
    except Exception:
        pass

    if not title:
        if " - " in stem:
            parts = stem.split(" - ", 1)
            if not artist:
                artist = parts[0].strip()
            title = parts[1].strip()
        else:
            title = stem

    return artist.strip(), title.strip(), album.strip()


def extract_cover_image(path):
    try:
        audio = MutagenFile(path)
        if audio is None:
            return None

        if hasattr(audio, 'tags') and audio.tags is not None:
            try:
                apics = audio.tags.getall("APIC")
                if apics:
                    return apics[0].data
            except Exception:
                pass

        if hasattr(audio, 'tags') and audio.tags and 'covr' in audio.tags:
            covers = audio.tags['covr']
            if covers:
                cover = covers[0]
                if isinstance(cover, bytes):
                    return cover
                try:
                    return bytes(cover)
                except Exception:
                    pass

        if hasattr(audio, 'pictures') and audio.pictures:
            return audio.pictures[0].data

        if hasattr(audio, 'tags') and audio.tags:
            import base64
            pictures = audio.tags.get('metadata_block_picture', [])
            if pictures:
                try:
                    data = base64.b64decode(pictures[0])
                    if len(data) > 32:
                        mime_len = int.from_bytes(data[4:8], 'big')
                        offset = 8 + mime_len
                        desc_len = int.from_bytes(data[offset:offset+4], 'big')
                        offset += 4 + desc_len
                        offset += 16
                        data_len = int.from_bytes(data[offset:offset+4], 'big')
                        return data[offset+4:offset+4+data_len]
                except Exception:
                    pass

        return None
    except Exception:
        return None


def search_cover_online(artist, title, album=None, timeout=10):
    term = f"{artist} {title}".strip() if artist else title.strip()
    if not term:
        return None

    url = (f"https://itunes.apple.com/search?term={quote(term)}"
           f"&media=music&entity=song&limit=1")

    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AudioPlayer/1.0",
        "Accept": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode('utf-8', errors='replace'))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError,
            json.JSONDecodeError):
        return None

    results = payload.get("results") or []
    if not results:
        return None

    artwork = results[0].get("artworkUrl100")
    if not artwork:
        return None
    return artwork.replace("/100x100bb.", "/600x600bb.")


def download_image(url, timeout=15):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AudioPlayer/1.0",
        "Accept": "image/*",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except Exception:
        return None


def make_placeholder_pixmap(size, bg_color, fg_color):
    pixmap = QPixmap(size, size)
    pixmap.fill(bg_color)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(fg_color, 2))
    margin = size * 0.15
    painter.drawEllipse(int(margin), int(margin), int(size - 2*margin), int(size - 2*margin))
    painter.setPen(fg_color)
    font = QFont()
    font.setPixelSize(int(size * 0.45))
    painter.setFont(font)
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, MUSIC_ICON)
    painter.end()
    return pixmap


class AudioCaptureWorker(QThread):
    levels_ready = pyqtSignal(object)
    capture_error = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._capture_enabled = threading.Event()
        self._capture_enabled.set()

    def set_capture_enabled(self, enabled):
        if enabled:
            self._capture_enabled.set()
        else:
            self._capture_enabled.clear()

    def run(self):
        try:
            import soundcard as sc

            sample_rate = 22050
            frame_size = 1024
            band_count = 32

            speaker = sc.default_speaker()
            if speaker is None:
                raise RuntimeError("No audio output device found.")

            mics = sc.all_microphones(include_loopback=True)
            microphone = None
            for mic in mics:
                if speaker.name.lower() in mic.name.lower():
                    microphone = mic
                    break

            if microphone is None:
                microphone = sc.get_microphone(id=speaker.name, include_loopback=True)

            window = np.hanning(frame_size)
            frequencies = np.fft.rfftfreq(frame_size, d=1.0 / sample_rate)
            edges = np.geomspace(50, sample_rate / 2, band_count + 1)
            normalizer = max(float(window.sum()) / 2, 1.0)

            band_bins = []
            for index in range(band_count):
                bins = np.flatnonzero(
                    (frequencies >= edges[index]) & (frequencies < edges[index + 1])
                )
                if bins.size == 0:
                    center = (edges[index] * edges[index + 1]) ** 0.5
                    bins = np.array([int(np.argmin(np.abs(frequencies - center)))])
                band_bins.append(bins)

            while not self.isInterruptionRequested():
                if not self._capture_enabled.wait(timeout=0.1):
                    continue

                with microphone.recorder(samplerate=sample_rate, channels=2, blocksize=frame_size) as recorder:
                    while self._capture_enabled.is_set() and not self.isInterruptionRequested():
                        samples = recorder.record(numframes=frame_size)
                        if samples is None or len(samples) == 0:
                            continue

                        samples = np.asarray(samples, dtype=np.float32)
                        mono = samples.mean(axis=1) if samples.ndim == 2 else samples

                        if len(mono) != frame_size:
                            continue

                        spectrum = np.abs(np.fft.rfft(mono * window))
                        levels = []

                        for bins in band_bins:
                            amplitude = float(np.sqrt(np.mean(spectrum[bins] ** 2)) / normalizer)
                            db = 20 * np.log10(amplitude + 1e-9)
                            levels.append(float(np.clip((db + 65) / 55, 0, 1)))

                        self.levels_ready.emit(levels)

        except Exception as error:
            if not self.isInterruptionRequested():
                self.capture_error.emit(str(error))


class GeniusSearchWorker(QThread):
    completed = pyqtSignal(str, object)
    failed = pyqtSignal(str, str)
    progress = pyqtSignal(str)

    def __init__(self, path, query, token, duration_ms, parent=None):
        super().__init__(parent)
        self.path = path
        self.query = query
        self.token = token
        self.duration_ms = duration_ms

    def run(self):
        try:
            genius = lyricsgenius.Genius(self.token)
            genius.verbose = False
            genius.timeout = 15
            genius.retries = 2

            song = genius.search_song(self.query)
            if not song or not song.lyrics:
                raise RuntimeError("Lyrics not found in Genius database.")

            lyrics = song.lyrics
            lyrics = re.sub(r'\b\d+\s*Embed\b', '', lyrics, flags=re.IGNORECASE)
            lyrics = re.sub(r'\n{3,}', '\n\n', lyrics).strip()

            end_time = (self.duration_ms / 1000.0) if self.duration_ms else 99999.0
            segments = [(0.0, end_time, lyrics)]

            self.completed.emit(self.path, segments)

        except Exception as error:
            if not self.isInterruptionRequested():
                self.failed.emit(self.path, f"Genius API Error:\n{error}")


class CoverFetchWorker(QThread):
    found = pyqtSignal(str, object, str)
    album_info = pyqtSignal(str, str)

    def __init__(self, path, use_local=True, use_online=True, parent=None):
        super().__init__(parent)
        self.path = path
        self.use_local = use_local
        self.use_online = use_online

    def run(self):
        if self.use_local:
            data = extract_cover_image(self.path)
            if data:
                img = QImage()
                if img.loadFromData(QByteArray(data)):
                    if not self.isInterruptionRequested():
                        self.found.emit(self.path, img, "local")
                    return
            if self.isInterruptionRequested():
                return

        if not self.use_online:
            return

        try:
            artist, title, album = get_track_metadata(self.path)
            if self.isInterruptionRequested():
                return

            url = search_cover_online(artist, title, album)
            if not url:
                return
            if self.isInterruptionRequested():
                return

            data = download_image(url)
            if not data:
                return

            img = QImage()
            if img.loadFromData(QByteArray(data)) and not img.isNull():
                if not self.isInterruptionRequested():
                    search_label = " / ".join(p for p in (artist, album, title) if p)
                    self.album_info.emit(self.path, search_label)
                    self.found.emit(self.path, img, "online")
        except Exception:
            pass


class AudioVisualizer(QWidget):
    MODES = ("bars", "circle", "wave")

    def __init__(self, parent=None, transparent_background=False, mode="bars"):
        super().__init__(parent)
        self.setMinimumHeight(70)
        self.transparent_background = transparent_background
        self.mode = mode if mode in self.MODES else "bars"
        self.background_color = QColor(0, 0, 0, 0) if transparent_background else QColor("#202331")
        self.bar_color = QColor("#6558d3")
        self.levels = [0.0] * 32

    def set_mode(self, mode):
        if mode in self.MODES and mode != self.mode:
            self.mode = mode
            self.update()

    def set_colors(self, background, accent):
        if not self.transparent_background:
            self.background_color = QColor(background)
        self.bar_color = QColor(accent)
        self.update()

    def set_levels(self, new_levels):
        if len(new_levels) != len(self.levels):
            return
        self.levels = [old * 0.35 + float(new) * 0.65 for old, new in zip(self.levels, new_levels)]
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if self.transparent_background:
            painter.fillRect(self.rect(), QColor(0, 0, 0, 0))
        else:
            painter.fillRect(self.rect(), self.background_color)

        draw_color = QColor(self.bar_color)
        if self.transparent_background:
            draw_color.setAlpha(180)

        if self.mode == "bars":
            self._draw_bars(painter, draw_color)
        elif self.mode == "circle":
            self._draw_circle(painter, draw_color)
        elif self.mode == "wave":
            self._draw_wave(painter, draw_color)

    def _draw_bars(self, painter, color):
        count = len(self.levels)
        gap = 3
        available_width = max(0, self.width() - gap * (count - 1))
        bar_width = max(1.0, available_width / count)
        baseline = self.height() - 5
        max_height = self.height() * 0.85
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        for index, level in enumerate(self.levels):
            height = max(3.0, max_height * level)
            x = index * (bar_width + gap)
            painter.drawRoundedRect(QRectF(x, baseline - height, bar_width, height), 2, 2)

    def _draw_circle(self, painter, color):
        count = len(self.levels)
        center_x = self.width() / 2
        center_y = self.height() / 2
        max_radius = min(self.width(), self.height()) / 2 * 0.85
        inner_radius = max_radius * 0.25
        pen = QPen(color)
        pen.setWidthF(max(2.0, (min(self.width(), self.height()) / count) * 0.55))
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        for i, level in enumerate(self.levels):
            angle = 2 * math.pi * (i + 0.5) / count
            bar_length = inner_radius + (max_radius - inner_radius) * level
            x1 = center_x + inner_radius * math.cos(angle)
            y1 = center_y + inner_radius * math.sin(angle)
            x2 = center_x + bar_length * math.cos(angle)
            y2 = center_y + bar_length * math.sin(angle)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawEllipse(QPointF(center_x, center_y), inner_radius * 0.35, inner_radius * 0.35)

    def _draw_wave(self, painter, color):
        count = len(self.levels)
        baseline = self.height() - 4
        max_height = self.height() * 0.82
        points = []
        for i, level in enumerate(self.levels):
            x = (i + 0.5) * self.width() / count
            y = baseline - max_height * level
            points.append((x, y))
        if not points:
            return
        path = QPainterPath()
        path.moveTo(QPointF(0, baseline))
        path.lineTo(QPointF(points[0][0], points[0][1]))
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            cx = (x1 + x2) / 2
            cy = (y1 + y2) / 2
            path.quadTo(QPointF(x1, y1), QPointF(cx, cy))
        path.lineTo(QPointF(points[-1][0], points[-1][1]))
        path.lineTo(QPointF(self.width(), baseline))
        path.closeSubpath()
        gradient = QLinearGradient(0, 0, 0, self.height())
        top_color = QColor(color)
        bottom_color = QColor(color)
        bottom_color.setAlpha(15 if self.transparent_background else 40)
        gradient.setColorAt(0.0, top_color)
        gradient.setColorAt(1.0, bottom_color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(gradient)
        painter.drawPath(path)
        line_path = QPainterPath()
        line_path.moveTo(QPointF(points[0][0], points[0][1]))
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            cx = (x1 + x2) / 2
            cy = (y1 + y2) / 2
            line_path.quadTo(QPointF(x1, y1), QPointF(cx, cy))
        line_path.lineTo(QPointF(points[-1][0], points[-1][1]))
        line_color = QColor(color)
        line_color.setAlpha(255 if not self.transparent_background else 220)
        pen = QPen(line_color)
        pen.setWidthF(2.0)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(line_path)


class MiniVisualizer(QWidget):
    def __init__(self, parent=None):
        super().__init__(
            parent,
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowTransparentForInput
        )
        self.setWindowTitle("Mini Visualizer")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)

        self.visualizer = AudioVisualizer(transparent_background=True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.visualizer)

    def set_colors(self, background, accent):
        self.visualizer.set_colors(background, accent)

    def set_levels(self, levels):
        self.visualizer.set_levels(levels)

    def set_mode(self, mode):
        self.visualizer.set_mode(mode)


class MiniVideoWindow(QWidget):
    closed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(
            parent,
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setWindowTitle("Mini Video")
        self.setFixedSize(360, 220)
        self._drag_pos = None

        self.video_player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.video_player.setAudioOutput(self.audio_output)
        self.audio_output.setMuted(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.header = QWidget()
        self.header.setObjectName("miniVideoHeader")
        self.header.setFixedHeight(24)
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(6, 0, 4, 0)

        self.title_label = QLabel("▷ Mini Video")
        self.title_label.setStyleSheet("font-size: 10px; font-weight: bold; color: #aab1c5;")

        self.close_button = QPushButton(CLOSE_ICON)
        self.close_button.setFixedSize(20, 20)
        self.close_button.clicked.connect(self._on_close)

        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.close_button)
        layout.addWidget(self.header)

        self.video_widget = QVideoWidget()
        self.video_widget.setStyleSheet("background-color: #000000; border: none;")
        self.video_player.setVideoOutput(self.video_widget)
        layout.addWidget(self.video_widget, 1)

        self.setStyleSheet("""
            MiniVideoWindow {
                background: #000000;
                border: none;
            }
            QWidget#miniVideoHeader {
                background: rgba(23, 25, 35, 200);
                border: none;
            }
            QPushButton {
                background: transparent;
                color: #edf0f7;
                border: none;
                font-size: 14px;
            }
            QPushButton:hover {
                color: #6558d3;
            }
        """)

        self.video_player.mediaStatusChanged.connect(self._on_media_status)

    def _on_close(self):
        self.hide()
        self.video_player.stop()
        self.closed.emit()

    def _on_media_status(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.closed.emit()

    def load_and_play(self, path, position_ms=0, rate=1.0):
        self.video_player.stop()
        self.video_player.setSource(QUrl.fromLocalFile(path))
        self.video_player.setPlaybackRate(rate)
        if position_ms > 0:
            QTimer.singleShot(100, lambda: self._seek_and_play(position_ms))
        else:
            self.video_player.play()

    def _seek_and_play(self, position_ms):
        self.video_player.setPosition(position_ms)
        self.video_player.play()

    def sync_position(self, position_ms):
        if self.video_player.isPlaying():
            current = self.video_player.position()
            if abs(current - position_ms) > 500:
                self.video_player.setPosition(position_ms)

    def sync_playback_state(self, is_playing):
        if is_playing:
            if not self.video_player.isPlaying():
                self.video_player.play()
        else:
            if self.video_player.isPlaying():
                self.video_player.pause()

    def sync_rate(self, rate):
        self.video_player.setPlaybackRate(rate)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.header.geometry().contains(event.position().toPoint()):
                self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super().mouseReleaseEvent(event)

    def closeEvent(self, event):
        self.video_player.stop()
        self.closed.emit()
        super().closeEvent(event)


class TitleBar(QWidget):
    def __init__(self, parent, on_settings=None, on_mini=None, on_menu=None):
        super().__init__(parent)
        self.window = parent
        self.drag_position = None
        self.on_settings = on_settings
        self.on_mini = on_mini
        self.on_menu = on_menu
        self.setFixedHeight(42)
        self.title_label = QLabel("Player")

        self.menu_button = QPushButton(MENU_ICON)
        self.settings_button = QPushButton(SETTINGS_ICON)
        self.mini_button = QPushButton(MINI_ICON)
        self.minimize_button = QPushButton(MINIMIZE_ICON)
        self.fullscreen_button = QPushButton(FULLSCREEN_ICON)
        self.close_button = QPushButton(CLOSE_ICON)

        for btn in (self.menu_button, self.settings_button, self.mini_button,
                    self.minimize_button, self.fullscreen_button, self.close_button):
            btn.setFixedSize(36, 28)

        self.menu_button.setToolTip("Menu")
        self.settings_button.setToolTip("Settings")
        self.mini_button.setToolTip("Mini-player")
        self.fullscreen_button.setToolTip("Fullscreen (F11)")

        # Меню с пунктом "Руководство"
        self.app_menu = QMenu(self.menu_button)
        if self.on_menu:
            help_action = self.app_menu.addAction(HELP_ICON + " " + "Help")
            help_action.triggered.connect(self.on_menu)
        self.menu_button.setMenu(self.app_menu)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 4, 8, 4)
        layout.addWidget(self.title_label)
        layout.addStretch()
        layout.addWidget(self.menu_button)
        layout.addWidget(self.settings_button)
        layout.addWidget(self.mini_button)
        layout.addWidget(self.minimize_button)
        layout.addWidget(self.fullscreen_button)
        layout.addWidget(self.close_button)

        if self.on_settings:
            self.settings_button.clicked.connect(self.on_settings)
        if self.on_mini:
            self.mini_button.clicked.connect(self.on_mini)
        self.minimize_button.clicked.connect(self.window.showMinimized)
        self.fullscreen_button.clicked.connect(self.window.toggle_fullscreen)
        self.close_button.clicked.connect(self.window.close)

    def mousePressEvent(self, event):
        if self.window.isFullScreen():
            super().mousePressEvent(event)
            return
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.window.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self.window.isFullScreen():
            super().mouseMoveEvent(event)
            return
        if self.drag_position is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.window.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        self.drag_position = None

    def update_text(self, lang_code):
        tr = TRANSLATIONS[lang_code]
        self.title_label.setText(tr["title_bar"])
        self.fullscreen_button.setToolTip(tr["tooltip_fullscreen"])
        self.settings_button.setToolTip(tr["tooltip_settings"])
        self.mini_button.setToolTip(tr["tooltip_mini_player"])
        self.menu_button.setToolTip(tr["tooltip_menu"])
        # Обновляем текст пункта меню "Руководство"
        if not self.app_menu.isEmpty():
            self.app_menu.actions()[0].setText(f"{HELP_ICON} {tr['menu_help']}")


class SettingsDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.main_window = parent
        self.setWindowTitle("Settings")
        self.setWindowFlags(
            Qt.WindowType.Dialog
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setModal(True)
        self._drag_pos = None
        self.resize(440, 620)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if event.position().y() < 60:
                self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super().mouseReleaseEvent(event)


class HelpDialog(QDialog):
    """Диалог руководства пользователя."""

    def __init__(self, parent):
        super().__init__(parent)
        self.main_window = parent
        self.setWindowTitle("Help")
        self.setWindowFlags(
            Qt.WindowType.Dialog
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setModal(False)  # Не модальный, чтобы можно было читать и пользоваться плеером
        self._drag_pos = None
        self.resize(600, 650)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if event.position().y() < 60:
                self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super().mouseReleaseEvent(event)


class AudioPlayer(QMainWindow):
    def __init__(self):
        super().__init__()

        self.settings = QSettings("AudioPlayer", "AudioPlayer")

        self.lang = str(self.settings.value("language", "ru"))
        if self.lang not in TRANSLATIONS:
            self.lang = "ru"

        self.theme = str(self.settings.value("theme", "Тёмная"))
        if self.theme not in ("Тёмная", "Светлая", "Dark", "Light"):
            self.theme = "Тёмная"
        self.internal_theme = "dark" if self.theme in ("Dark", "Тёмная") else "light"

        self.accent_color = str(self.settings.value("accent_color", "#6558d3"))
        if not QColor(self.accent_color).isValid():
            self.accent_color = "#6558d3"

        try:
            self.font_size = int(self.settings.value("font_size", 14))
        except (TypeError, ValueError):
            self.font_size = 14
        self.font_size = max(10, min(22, self.font_size))

        self.font_family = str(self.settings.value("font_family", ""))
        self.font_style = str(self.settings.value("font_style", "normal"))
        if self.font_style not in FONT_STYLES:
            self.font_style = "normal"

        self.lyrics_search_enabled = self.settings.value("lyrics_search_enabled", True, type=bool)
        self.covers_mode = str(self.settings.value("covers_mode", "online"))
        if self.covers_mode not in ("off", "local", "online"):
            self.covers_mode = "online"

        self.visualizer_mode = str(self.settings.value("visualizer_mode", "bars"))
        if self.visualizer_mode not in AudioVisualizer.MODES:
            self.visualizer_mode = "bars"

        self.genius_token = str(self.settings.value("genius_token", ""))
        self.auto_search_lyrics = self.settings.value("auto_search_lyrics", True, type=bool)

        self.files = []
        self.durations = {}
        self.current_index = -1

        self.is_playing = False
        self.is_paused = False
        self.is_seeking = False
        self.is_video_mode = False
        self.position_offset_ms = 0
        self.play_started_at = 0.0
        self.current_playback_rate = 1.0

        self.transcripts = {}
        self.active_transcript_path = None
        self.active_segment_index = -1
        self.search_workers = []

        self.cover_cache = {}
        self.cover_source = {}
        self.current_cover_worker = None

        self.setWindowTitle(self.tr("app_title"))
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)

        icon_path = Path(__file__).resolve().parent / "icon.ico"
        if icon_path.is_file():
            self.setWindowIcon(QIcon(str(icon_path)))

        self.resize(900, 700)
        self.setAcceptDrops(True)

        self._apply_layout_direction()

        self.media_player = QMediaPlayer()
        self.media_audio_output = QAudioOutput()
        self.media_player.setAudioOutput(self.media_audio_output)
        self.media_audio_output.setVolume(0.7)
        self.media_player.mediaStatusChanged.connect(self._on_media_status_changed)

        self.build_ui()
        self.connect_signals()
        self.apply_personalization()
        self.update_ui_text()

        QShortcut(QKeySequence(Qt.Key.Key_F11), self, self.toggle_fullscreen)
        QShortcut(QKeySequence(Qt.Key.Key_Escape), self, self.exit_fullscreen)
        QShortcut(QKeySequence(Qt.Key.Key_F1), self, self.open_help)

        self.mini_window = MiniVisualizer()
        self.mini_window.set_colors(self.visualizer_background, self.accent_color)
        self.mini_window.set_mode(self.visualizer_mode)

        self.mini_video_window = MiniVideoWindow()
        self.mini_video_window.closed.connect(self._on_mini_video_closed)

        self.capture_worker = AudioCaptureWorker(self)
        self.capture_worker.levels_ready.connect(self.update_visualizers)
        self.capture_worker.capture_error.connect(self.show_capture_error)
        self.capture_worker.start()

        self.timer = QTimer(self)
        self.timer.setInterval(150)
        self.timer.timeout.connect(self.update_playback)
        self.timer.start()

        self.mini_sync_timer = QTimer(self)
        self.mini_sync_timer.setInterval(1000)
        self.mini_sync_timer.timeout.connect(self._sync_mini_video)
        self.mini_sync_timer.start()

    def tr(self, key):
        return TRANSLATIONS[self.lang].get(key, key)

    def _apply_layout_direction(self):
        if self.lang in RTL_LANGUAGES:
            self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        else:
            self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

    def _get_font_css(self):
        parts = []
        if self.font_family:
            parts.append(f"font-family: '{self.font_family}';")
        parts.append("font-weight: bold;" if self.font_style in ("bold", "bold_italic") else "font-weight: normal;")
        parts.append("font-style: italic;" if self.font_style in ("italic", "bold_italic") else "font-style: normal;")
        return " ".join(parts)

    def update_ui_text(self):
        self.setWindowTitle(self.tr("app_title"))
        self.title_bar.update_text(self.lang)

        self.track_label.setText(self.tr("track_placeholder"))
        self.add_button.setText(self.tr("add_files_btn"))
        self.add_menu.actions()[0].setText(self.tr("menu_add_files"))
        self.add_menu.actions()[1].setText(self.tr("menu_add_folder"))

        self.previous_button.setText(self.tr("prev_btn"))
        self.next_button.setText(self.tr("next_btn"))
        self.back_10_button.setText(self.tr("back_10s"))
        self.forward_10_button.setText(self.tr("forward_10s"))
        self.shuffle_button.setText(self.tr("shuffle_btn"))
        self.shuffle_button.setToolTip(self.tr("tooltip_shuffle"))

        if hasattr(self, 'vol_label'):
            self.vol_label.setText(self.tr("volume_label"))
        if hasattr(self, 'speed_label'):
            self.speed_label.setText(self.tr("speed_label"))

        self._update_lyrics_visibility()

        if self.lyrics_search_enabled:
            self.search_query_edit.setPlaceholderText(self.tr("search_placeholder"))
            self.auto_search_cb.setText(self.tr("auto_search_cb"))
            self.search_button.setText(self.tr("search_btn"))
            if not self.active_transcript_path:
                self.current_caption.setText(self.tr("caption_default"))

        if hasattr(self, 'cover_label'):
            self._update_cover_visibility()

    def _update_lyrics_visibility(self):
        if hasattr(self, 'lyrics_panel'):
            self.lyrics_panel.setVisible(self.lyrics_search_enabled)

    def _update_cover_visibility(self):
        if not hasattr(self, 'cover_label'):
            return
        if self.covers_mode == "off":
            self.cover_label.setVisible(False)
        else:
            self.cover_label.setVisible(True)
            self._update_cover_placeholder()

    def _update_cover_placeholder(self):
        if not hasattr(self, 'cover_label'):
            return
        if self.internal_theme == "light":
            bg, fg = QColor("#e5e7ef"), QColor("#626a7d")
        else:
            bg, fg = QColor("#303548"), QColor("#aab1c5")
        placeholder = make_placeholder_pixmap(180, bg, fg)
        self.cover_label.setPixmap(placeholder)

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()
        self._schedule_raise_mini()

    def exit_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
            self._schedule_raise_mini()

    def changeEvent(self, event):
        if event.type() == QEvent.Type.WindowStateChange:
            self._schedule_raise_mini()
        super().changeEvent(event)

    def _schedule_raise_mini(self):
        QTimer.singleShot(150, self._raise_mini_windows)

    def _raise_mini_windows(self):
        for win in (self.mini_window, self.mini_video_window):
            if win.isVisible():
                win.setWindowFlags(win.windowFlags())
                win.show()
                win.raise_()

    def build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.title_bar = TitleBar(
            self,
            on_settings=self.open_settings,
            on_mini=self.toggle_mini_visualizer,
            on_menu=self.open_help,
        )
        main_layout.addWidget(self.title_bar)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setHandleWidth(6)
        main_layout.addWidget(self.splitter, 1)

        self.left_panel = QWidget()
        left_layout = QVBoxLayout(self.left_panel)
        left_layout.setContentsMargins(16, 16, 8, 16)
        left_layout.setSpacing(12)

        self.track_label = QLabel()
        self.track_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.track_label.setObjectName("track")
        left_layout.addWidget(self.track_label)

        self.cover_label = QLabel()
        self.cover_label.setFixedSize(180, 180)
        self.cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cover_label.setObjectName("coverLabel")
        self._update_cover_placeholder()

        cover_container = QHBoxLayout()
        cover_container.addStretch()
        cover_container.addWidget(self.cover_label)
        cover_container.addStretch()
        left_layout.addLayout(cover_container)

        self.playlist = QListWidget()
        left_layout.addWidget(self.playlist, 1)

        controls = QHBoxLayout()
        controls.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.add_button = QPushButton()
        self.add_menu = QMenu(self.add_button)
        self.add_menu.addAction("", self.add_files)
        self.add_menu.addAction("", self.add_folder)
        self.add_button.setMenu(self.add_menu)

        self.previous_button = QPushButton()
        self.play_button = QPushButton(PLAY_ICON)
        self.next_button = QPushButton()

        self.play_button.setObjectName("play")

        controls.addWidget(self.add_button)
        controls.addWidget(self.previous_button)
        controls.addWidget(self.play_button)
        controls.addWidget(self.next_button)
        left_layout.addLayout(controls)

        seek_layout = QHBoxLayout()
        self.back_10_button = QPushButton()
        self.forward_10_button = QPushButton()
        self.shuffle_button = QPushButton()
        seek_layout.addWidget(self.back_10_button)
        seek_layout.addWidget(self.shuffle_button)
        seek_layout.addStretch()
        seek_layout.addWidget(self.forward_10_button)
        left_layout.addLayout(seek_layout)

        self.position_slider = QSlider(Qt.Orientation.Horizontal)
        self.position_slider.setRange(0, 0)
        self.position_slider.setEnabled(False)
        left_layout.addWidget(self.position_slider)

        time_layout = QHBoxLayout()
        self.current_time_label = QLabel("00:00")
        self.duration_label = QLabel("--:--")
        time_layout.addWidget(self.current_time_label)
        time_layout.addStretch()
        time_layout.addWidget(self.duration_label)
        left_layout.addLayout(time_layout)

        volume_layout = QHBoxLayout()
        self.vol_label = QLabel("Volume")
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(70)
        volume_layout.addWidget(self.vol_label)
        volume_layout.addWidget(self.volume_slider)

        self.speed_label = QLabel("Speed:")
        self.speed_combo = QComboBox()
        self.speed_combo.addItems(["0.5x", "0.75x", "1.0x", "1.25x", "1.5x", "2.0x"])
        self.speed_combo.setCurrentText("1.0x")
        self.speed_combo.setFixedWidth(70)
        self.speed_combo.currentTextChanged.connect(self.change_playback_speed)
        volume_layout.addWidget(self.speed_label)
        volume_layout.addWidget(self.speed_combo)

        left_layout.addLayout(volume_layout)

        self.splitter.addWidget(self.left_panel)

        self.right_panel = QWidget()
        right_layout = QVBoxLayout(self.right_panel)
        right_layout.setContentsMargins(12, 12, 12, 12)
        right_layout.setSpacing(10)

        self.right_stack = QStackedWidget()

        audio_page = QWidget()
        audio_layout = QVBoxLayout(audio_page)
        audio_layout.setContentsMargins(0, 0, 0, 0)
        audio_layout.setSpacing(10)

        self.visualizer = AudioVisualizer(mode=self.visualizer_mode)
        audio_layout.addWidget(self.visualizer)

        self.status_label = QLabel("")
        self.status_label.setWordWrap(True)
        audio_layout.addWidget(self.status_label)

        self.lyrics_panel = QWidget()
        lyrics_panel_layout = QVBoxLayout(self.lyrics_panel)
        lyrics_panel_layout.setContentsMargins(0, 0, 0, 0)
        lyrics_panel_layout.setSpacing(8)

        action_layout = QHBoxLayout()
        self.search_query_edit = QLineEdit()
        self.auto_search_cb = QCheckBox()
        self.auto_search_cb.setChecked(self.auto_search_lyrics)
        self.search_button = QPushButton()

        action_layout.addWidget(self.search_query_edit, 1)
        action_layout.addWidget(self.auto_search_cb)
        action_layout.addWidget(self.search_button)
        lyrics_panel_layout.addLayout(action_layout)

        self.current_caption = QLabel()
        self.current_caption.setWordWrap(True)
        self.current_caption.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lyrics_panel_layout.addWidget(self.current_caption)

        self.transcript_view = QTextBrowser()
        self.transcript_view.setMinimumHeight(150)
        self.transcript_view.setOpenExternalLinks(False)
        lyrics_panel_layout.addWidget(self.transcript_view, 1)

        audio_layout.addWidget(self.lyrics_panel, 1)
        self.right_stack.addWidget(audio_page)

        video_page = QWidget()
        video_layout = QVBoxLayout(video_page)
        video_layout.setContentsMargins(0, 0, 0, 0)
        video_layout.setSpacing(10)

        self.video_widget = QVideoWidget()
        self.video_widget.setMinimumHeight(300)
        self.video_widget.setStyleSheet("background-color: #000000;")
        self.media_player.setVideoOutput(self.video_widget)
        video_layout.addWidget(self.video_widget, 1)

        self.video_status_label = QLabel("Video Mode")
        self.video_status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_status_label.setWordWrap(True)
        video_layout.addWidget(self.video_status_label)

        self.right_stack.addWidget(video_page)

        right_layout.addWidget(self.right_stack, 1)

        self.splitter.addWidget(self.right_panel)
        self.splitter.setSizes([350, 550])

    def connect_signals(self):
        self.play_button.clicked.connect(self.toggle_playback)
        self.previous_button.clicked.connect(self.previous_track)
        self.next_button.clicked.connect(self.next_track)
        self.search_button.clicked.connect(self.start_genius_search)
        self.back_10_button.clicked.connect(lambda: self.seek_by(-10))
        self.forward_10_button.clicked.connect(lambda: self.seek_by(10))
        self.shuffle_button.clicked.connect(self.shuffle_playlist)

        self.playlist.itemDoubleClicked.connect(self.play_selected)
        self.playlist.currentRowChanged.connect(self.on_playlist_selection)
        self.position_slider.sliderPressed.connect(self.start_seeking)
        self.position_slider.sliderReleased.connect(self.finish_seeking)
        self.volume_slider.valueChanged.connect(self.set_volume)
        self.search_query_edit.returnPressed.connect(self.start_genius_search)
        self.auto_search_cb.stateChanged.connect(self.on_auto_search_toggled)

    def on_auto_search_toggled(self, state):
        self.auto_search_lyrics = bool(state)
        self.settings.setValue("auto_search_lyrics", self.auto_search_lyrics)

    def change_playback_speed(self, speed_str):
        rate = float(speed_str.replace("x", ""))
        self.current_playback_rate = rate
        self.media_player.setPlaybackRate(rate)
        if self.mini_video_window.isVisible():
            self.mini_video_window.sync_rate(rate)

    def apply_personalization(self):
        accent = QColor(self.accent_color)
        accent_hex = accent.name()
        accent_hover = accent.lighter(115).name()
        accent_text = "#202331" if accent.lightness() > 150 else "#ffffff"

        if self.internal_theme == "light":
            background, surface, foreground = "#f3f4f8", "#ffffff", "#202331"
            secondary, border, button = "#626a7d", "#d6d9e2", "#e5e7ef"
            button_hover, slider_groove, title_surface = "#d8dbe6", "#d6d9e2", "#e5e7ef"
            cover_bg, cover_border = "#e5e7ef", "#d6d9e2"
        else:
            background, surface, foreground = "#171923", "#202331", "#edf0f7"
            secondary, border, button = "#aab1c5", "#34394b", "#303548"
            button_hover, slider_groove, title_surface = "#414861", "#393e50", "#202331"
            cover_bg, cover_border = "#303548", "#34394b"

        self.visualizer_background = surface

        font_css = self._get_font_css()

        self.setStyleSheet(f"""
            QMainWindow, QWidget {{ background-color: {background}; color: {foreground}; font-size: {self.font_size}px; {font_css} }}
            QLabel#track {{ color: {secondary}; font-size: {self.font_size + 2}px; padding: 6px; }}
            QLabel#coverLabel {{
                background: {cover_bg};
                border: 1px solid {cover_border};
                border-radius: 8px;
            }}
            QListWidget, QTextBrowser, QLineEdit {{ 
                background: {surface}; border: 1px solid {border}; border-radius: 8px; padding: 6px; 
            }}
            QListWidget::item {{ padding: 8px; border-radius: 5px; }}
            QListWidget::item:selected {{ background: {accent_hex}; color: {accent_text}; }}

            QPushButton {{ 
                background: {button}; 
                color: {foreground};
                border: none; 
                border-radius: 8px; 
                padding: 9px 14px;
                font-size: {self.font_size}px;
            }}
            QPushButton:hover {{ background: {button_hover}; }}

            QPushButton#play {{ 
                background: {accent_hex}; 
                color: {accent_text};
                font-size: {self.font_size + 4}px;
                min-width: 48px;
                min-height: 40px;
            }}
            QPushButton#play:hover {{ background: {accent_hover}; }}

            QSlider::groove:horizontal {{ height: 5px; background: {slider_groove}; border-radius: 2px; }}
            QSlider::handle:horizontal {{ background: {accent_hex}; width: 14px; margin: -5px 0; border-radius: 7px; }}
            QSlider::sub-page:horizontal {{ background: {accent_hex}; border-radius: 2px; }}
            QCheckBox {{ color: {foreground}; background: transparent; }}
            QSplitter::handle {{ background-color: {border}; border-radius: 3px; }}
            QSplitter::handle:hover {{ background-color: {accent_hex}; }}

            QMenu {{
                background: {surface};
                color: {foreground};
                border: 1px solid {border};
                border-radius: 6px;
                padding: 4px;
            }}
            QMenu::item {{ padding: 6px 20px; border-radius: 4px; }}
            QMenu::item:selected {{ background: {accent_hex}; color: {accent_text}; }}
        """)

        self.title_bar.setStyleSheet(f"""
            QWidget {{ background: {title_surface}; }}
            QLabel {{ background: transparent; font-weight: bold; }}
            QPushButton {{ 
                background: {button}; 
                color: {foreground};
                border: none; 
                border-radius: 5px; 
                padding: 4px 8px;
            }}
            QPushButton:hover {{ background: {button_hover}; }}
        """)

        self.visualizer.set_colors(surface, accent_hex)
        if hasattr(self, "mini_window"):
            self.mini_window.set_colors(surface, accent_hex)
        if self.active_transcript_path:
            self.render_transcript(self.active_segment_index)

    def open_settings(self):
        dialog = SettingsDialog(self)
        if self.lang in RTL_LANGUAGES:
            dialog.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        else:
            dialog.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

        main_layout = QVBoxLayout(dialog)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        header = QWidget()
        header.setObjectName("settingsHeader")
        header.setFixedHeight(50)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 0, 12, 0)

        title_label = QLabel(self.tr("dialog_settings_title"))
        title_label.setStyleSheet("font-weight: bold; font-size: 16px; background: transparent;")

        close_btn = QPushButton(CLOSE_ICON)
        close_btn.setFixedSize(32, 28)
        close_btn.clicked.connect(dialog.reject)

        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(close_btn)
        main_layout.addWidget(header)

        content = QWidget()
        content.setObjectName("settingsContent")
        form = QFormLayout(content)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(14)

        lang_box = QComboBox()
        lang_box.addItem(self.tr("lang_ru"), "ru")
        lang_box.addItem(self.tr("lang_en"), "en")
        lang_box.addItem(self.tr("lang_tr"), "tr")
        lang_box.addItem(self.tr("lang_fa"), "fa")
        current_lang_idx = lang_box.findData(self.lang)
        if current_lang_idx != -1:
            lang_box.setCurrentIndex(current_lang_idx)
        form.addRow(self.tr("dialog_language"), lang_box)

        theme_box = QComboBox()
        theme_box.addItem(self.tr("theme_dark"), "dark")
        theme_box.addItem(self.tr("theme_light"), "light")
        theme_box.setCurrentIndex(0 if self.internal_theme == "dark" else 1)
        form.addRow(self.tr("dialog_theme"), theme_box)

        font_spin = QSpinBox()
        font_spin.setRange(10, 22)
        font_spin.setValue(self.font_size)
        form.addRow(self.tr("dialog_font_size"), font_spin)

        font_family_box = QComboBox()
        font_family_box.addItem(self.tr("font_default"), "")
        for font_name in AVAILABLE_FONTS:
            if font_name:
                font_family_box.addItem(font_name, font_name)
        current_family_idx = font_family_box.findData(self.font_family)
        if current_family_idx != -1:
            font_family_box.setCurrentIndex(current_family_idx)
        form.addRow(self.tr("dialog_font_family"), font_family_box)

        font_style_box = QComboBox()
        font_style_box.addItem(self.tr("font_style_normal"), "normal")
        font_style_box.addItem(self.tr("font_style_bold"), "bold")
        font_style_box.addItem(self.tr("font_style_italic"), "italic")
        font_style_box.addItem(self.tr("font_style_bold_italic"), "bold_italic")
        current_style_idx = font_style_box.findData(self.font_style)
        if current_style_idx != -1:
            font_style_box.setCurrentIndex(current_style_idx)
        form.addRow(self.tr("dialog_font_style"), font_style_box)

        viz_mode_box = QComboBox()
        viz_mode_box.addItem(self.tr("viz_bars"), "bars")
        viz_mode_box.addItem(self.tr("viz_circle"), "circle")
        viz_mode_box.addItem(self.tr("viz_wave"), "wave")
        viz_mode_box.setCurrentIndex(viz_mode_box.findData(self.visualizer_mode))
        form.addRow(self.tr("dialog_viz_mode"), viz_mode_box)

        color_button = QPushButton()
        selected_color = QColor(self.accent_color)

        def update_color_button():
            text_color = "#202331" if selected_color.lightness() > 150 else "#ffffff"
            color_button.setText(selected_color.name())
            color_button.setStyleSheet(
                f"background-color: {selected_color.name()}; color: {text_color}; "
                f"border: none; border-radius: 6px; padding: 6px 12px; min-width: 100px;"
            )

        def choose_color():
            nonlocal selected_color
            color = QColorDialog.getColor(selected_color, dialog, "Color")
            if color.isValid():
                selected_color = color
                update_color_button()

        color_button.clicked.connect(choose_color)
        update_color_button()
        form.addRow(self.tr("dialog_accent_color"), color_button)

        lyrics_check = QCheckBox()
        lyrics_check.setChecked(self.lyrics_search_enabled)
        form.addRow(self.tr("dialog_enable_lyrics"), lyrics_check)

        covers_mode_box = QComboBox()
        covers_mode_box.addItem(self.tr("covers_off"), "off")
        covers_mode_box.addItem(self.tr("covers_local"), "local")
        covers_mode_box.addItem(self.tr("covers_local_online"), "online")
        current_covers_idx = covers_mode_box.findData(self.covers_mode)
        if current_covers_idx != -1:
            covers_mode_box.setCurrentIndex(current_covers_idx)
        form.addRow(self.tr("dialog_covers_mode"), covers_mode_box)

        token_edit = QLineEdit(self.genius_token)
        token_edit.setEchoMode(QLineEdit.EchoMode.Password)
        token_edit.setPlaceholderText("Client Access Token")
        form.addRow(self.tr("dialog_genius_token"), token_edit)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)

        main_layout.addWidget(content, 1)

        background = "#f3f4f8" if self.internal_theme == "light" else "#171923"
        surface = "#ffffff" if self.internal_theme == "light" else "#202331"
        foreground = "#202331" if self.internal_theme == "light" else "#edf0f7"
        border = "#d6d9e2" if self.internal_theme == "light" else "#34394b"
        button_bg = "#e5e7ef" if self.internal_theme == "light" else "#303548"
        button_hover = "#d8dbe6" if self.internal_theme == "light" else "#414861"
        accent_hex = QColor(self.accent_color).name()
        accent_text = "#202331" if QColor(self.accent_color).lightness() > 150 else "#ffffff"

        dialog.setStyleSheet(f"""
            SettingsDialog {{ 
                background-color: {background};
                color: {foreground};
                border: 1px solid {border};
                border-radius: 10px;
            }}
            QWidget#settingsHeader {{
                background-color: {surface};
                border-bottom: 1px solid {border};
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
            }}
            QWidget#settingsContent {{
                background-color: {background};
                border-bottom-left-radius: 10px;
                border-bottom-right-radius: 10px;
            }}
            QLabel {{
                color: {foreground};
                background: transparent;
            }}
            QComboBox, QSpinBox, QLineEdit {{
                background: {surface};
                color: {foreground};
                border: 1px solid {border};
                border-radius: 6px;
                padding: 5px 8px;
            }}

            QPushButton {{
                background: {button_bg};
                color: {foreground};
                border: none;
                border-radius: 6px;
                padding: 8px 14px;
                font-size: {self.font_size}px;
            }}
            QPushButton:hover {{ background: {button_hover}; }}

            QDialogButtonBox QPushButton[text="OK"] {{
                background: {accent_hex};
                color: {accent_text};
            }}
            QDialogButtonBox QPushButton[text="OK"]:hover {{
                background: {QColor(self.accent_color).lighter(115).name()};
            }}
        """)

        if self.isVisible():
            geo = self.geometry()
            dialog.move(
                geo.center().x() - dialog.width() // 2,
                geo.center().y() - dialog.height() // 2
            )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.lang = lang_box.currentData()
            new_theme = theme_box.currentData()
            self.internal_theme = new_theme
            self.theme = self.tr("theme_dark") if new_theme == "dark" else self.tr("theme_light")

            self.font_size = font_spin.value()
            self.font_family = font_family_box.currentData()
            self.font_style = font_style_box.currentData()
            self.accent_color = selected_color.name()
            self.genius_token = token_edit.text().strip()
            self.visualizer_mode = viz_mode_box.currentData()
            self.lyrics_search_enabled = lyrics_check.isChecked()
            self.covers_mode = covers_mode_box.currentData()

            self.settings.setValue("language", self.lang)
            self.settings.setValue("theme", self.theme)
            self.settings.setValue("font_size", self.font_size)
            self.settings.setValue("font_family", self.font_family)
            self.settings.setValue("font_style", self.font_style)
            self.settings.setValue("accent_color", self.accent_color)
            self.settings.setValue("genius_token", self.genius_token)
            self.settings.setValue("visualizer_mode", self.visualizer_mode)
            self.settings.setValue("lyrics_search_enabled", self.lyrics_search_enabled)
            self.settings.setValue("covers_mode", self.covers_mode)

            self._apply_layout_direction()
            self.visualizer.set_mode(self.visualizer_mode)
            self.mini_window.set_mode(self.visualizer_mode)
            self.apply_personalization()
            self.update_ui_text()

            if 0 <= self.current_index < len(self.files):
                self._load_cover_for_current_track()

    def open_help(self):
        """Открывает диалог руководства пользователя."""
        dialog = HelpDialog(self)
        if self.lang in RTL_LANGUAGES:
            dialog.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        else:
            dialog.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

        main_layout = QVBoxLayout(dialog)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Заголовок
        header = QWidget()
        header.setObjectName("helpHeader")
        header.setFixedHeight(50)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 0, 12, 0)

        title_label = QLabel(f"{HELP_ICON}  {self.tr('dialog_help_title')}")
        title_label.setStyleSheet("font-weight: bold; font-size: 16px; background: transparent;")

        close_btn = QPushButton(CLOSE_ICON)
        close_btn.setFixedSize(32, 28)
        close_btn.clicked.connect(dialog.close)

        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(close_btn)
        main_layout.addWidget(header)

        # Содержимое — QTextBrowser с HTML-руководством
        help_browser = QTextBrowser()
        help_browser.setObjectName("helpContent")
        help_browser.setOpenExternalLinks(True)
        help_browser.setHtml(HELP_CONTENT.get(self.lang, HELP_CONTENT["en"]))
        main_layout.addWidget(help_browser, 1)

        # Стилизация
        background = "#f3f4f8" if self.internal_theme == "light" else "#171923"
        surface = "#ffffff" if self.internal_theme == "light" else "#202331"
        foreground = "#202331" if self.internal_theme == "light" else "#edf0f7"
        border = "#d6d9e2" if self.internal_theme == "light" else "#34394b"
        button_bg = "#e5e7ef" if self.internal_theme == "light" else "#303548"
        button_hover = "#d8dbe6" if self.internal_theme == "light" else "#414861"
        accent_hex = QColor(self.accent_color).name()

        dialog.setStyleSheet(f"""
            HelpDialog {{ 
                background-color: {background};
                color: {foreground};
                border: 1px solid {border};
                border-radius: 10px;
            }}
            QWidget#helpHeader {{
                background-color: {surface};
                border-bottom: 1px solid {border};
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
            }}
            QTextBrowser#helpContent {{
                background-color: {background};
                color: {foreground};
                border: none;
                border-bottom-left-radius: 10px;
                border-bottom-right-radius: 10px;
                padding: 16px;
                font-size: {self.font_size}px;
            }}
            QTextBrowser#helpContent h2 {{
                color: {accent_hex};
                font-size: {self.font_size + 6}px;
                margin-bottom: 10px;
            }}
            QTextBrowser#helpContent h3 {{
                color: {accent_hex};
                font-size: {self.font_size + 2}px;
                margin-top: 14px;
                margin-bottom: 6px;
            }}
            QTextBrowser#helpContent ul {{
                margin-left: 10px;
            }}
            QTextBrowser#helpContent li {{
                margin-bottom: 4px;
            }}
            QTextBrowser#helpContent b {{
                color: {accent_hex};
            }}
            QLabel {{
                color: {foreground};
                background: transparent;
            }}
            QPushButton {{
                background: {button_bg};
                color: {foreground};
                border: none;
                border-radius: 5px;
                padding: 4px 8px;
            }}
            QPushButton:hover {{
                background: {button_hover};
            }}
        """)

        # Центрируем диалог
        if self.isVisible():
            geo = self.geometry()
            dialog.move(
                geo.center().x() - dialog.width() // 2,
                geo.center().y() - dialog.height() // 2
            )

        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def add_files(self):
        ext_list = " ".join(f"*{e}" for e in sorted(ALL_MEDIA_EXTENSIONS))
        filter_str = f"{self.tr('filter_media').format(ext_list)};;{self.tr('filter_all')}"
        paths, _ = QFileDialog.getOpenFileNames(self, self.tr("file_dialog_title"), "", filter_str)
        self.add_paths(paths)

    def add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, self.tr("folder_dialog_title"))
        if not folder:
            return

        folder_path = Path(folder)
        media_files = []
        for ext in ALL_MEDIA_EXTENSIONS:
            media_files.extend(folder_path.rglob(f"*{ext}"))
            media_files.extend(folder_path.rglob(f"*{ext.upper()}"))

        unique_files = list({str(f.resolve()) for f in media_files})

        if not unique_files:
            self.status_label.setText(self.tr("status_folder_empty"))
            return

        audio_count = sum(1 for f in unique_files if self._is_audio_file(f))
        video_count = sum(1 for f in unique_files if self._is_video_file(f))
        self.status_label.setText(self.tr("status_folder_found").format(audio_count, video_count))
        self.add_paths(unique_files)

    def add_paths(self, paths):
        rejected = []
        added_audio = 0
        added_video = 0
        for raw_path in paths:
            try:
                file_path = Path(raw_path).expanduser().resolve(strict=True)
            except (OSError, RuntimeError, TypeError):
                rejected.append(str(raw_path))
                continue
            if not file_path.is_file():
                rejected.append(str(file_path))
                continue
            full_path = str(file_path)
            if not self._is_media_file(full_path):
                rejected.append(f"{file_path.name} (unsupported)")
                continue
            if any(existing.casefold() == full_path.casefold() for existing in self.files):
                continue
            self.files.append(full_path)

            icon = VIDEO_ICON if self._is_video_file(full_path) else MUSIC_ICON
            self.playlist.addItem(f"{icon} {file_path.name}")
            self.durations[full_path] = self.get_duration(full_path)

            if self._is_video_file(full_path):
                added_video += 1
            else:
                added_audio += 1

        if self.current_index == -1 and self.files:
            self.playlist.setCurrentRow(0)
        if rejected:
            self.status_label.setText(self.tr("status_rejected").format("\n".join(rejected[:3])))
        elif paths:
            msg_parts = []
            if added_audio:
                msg_parts.append(f"{added_audio} audio")
            if added_video:
                msg_parts.append(f"{added_video} video")
            if msg_parts:
                self.status_label.setText(self.tr("status_added").format(", ".join(msg_parts)))
            else:
                self.status_label.clear()

    def shuffle_playlist(self):
        if len(self.files) <= 1:
            self.status_label.setText(self.tr("status_shuffle_empty"))
            return

        current_file = None
        if 0 <= self.current_index < len(self.files):
            current_file = self.files[self.current_index]

        random.shuffle(self.files)

        self.playlist.clear()
        for file_path in self.files:
            icon = VIDEO_ICON if self._is_video_file(file_path) else MUSIC_ICON
            self.playlist.addItem(f"{icon} {Path(file_path).name}")

        if current_file:
            try:
                self.current_index = self.files.index(current_file)
                self.playlist.setCurrentRow(self.current_index)
            except ValueError:
                self.current_index = -1

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        paths = []
        for url in event.mimeData().urls():
            if url.isLocalFile():
                local_path = Path(url.toLocalFile())
                if local_path.is_dir():
                    for ext in ALL_MEDIA_EXTENSIONS:
                        for f in local_path.rglob(f"*{ext}"):
                            paths.append(str(f.resolve()))
                        for f in local_path.rglob(f"*{ext.upper()}"):
                            paths.append(str(f.resolve()))
                else:
                    paths.append(str(local_path.resolve()))
        self.add_paths(list(set(paths)))
        event.acceptProposedAction()

    @staticmethod
    def _is_video_file(path):
        return Path(path).suffix.lower() in VIDEO_EXTENSIONS

    @staticmethod
    def _is_audio_file(path):
        return Path(path).suffix.lower() in AUDIO_EXTENSIONS

    @staticmethod
    def _is_media_file(path):
        return Path(path).suffix.lower() in ALL_MEDIA_EXTENSIONS

    @staticmethod
    def get_duration(path):
        try:
            audio = MutagenFile(path)
            if audio and audio.info:
                return int(audio.info.length * 1000)
        except Exception:
            pass
        return None

    def on_playlist_selection(self, index):
        if index >= 0:
            self.current_index = index
            name = Path(self.files[index]).stem
            self.search_query_edit.setText(name.replace("_", " "))
            self._load_cover_for_current_track()

    def play_selected(self, item):
        self.play_track(self.playlist.row(item))

    def _switch_to_video_mode(self):
        self.is_video_mode = True
        self.right_stack.setCurrentIndex(1)
        if self.mini_window.isVisible():
            self.mini_window.hide()
        if self.mini_video_window.isVisible() and 0 <= self.current_index < len(self.files):
            path = self.files[self.current_index]
            if self._is_video_file(path):
                self.mini_video_window.load_and_play(path, 0, self.current_playback_rate)
            else:
                self.mini_video_window.hide()
        self._update_cover_visibility()

    def _switch_to_audio_mode(self):
        self.is_video_mode = False
        self.right_stack.setCurrentIndex(0)
        if self.mini_video_window.isVisible():
            self.mini_video_window.hide()
        self._update_cover_visibility()

    def _on_media_status_changed(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.next_track()
        elif status == QMediaPlayer.MediaStatus.InvalidMedia:
            self.status_label.setText(self.tr("status_video_codec"))
            self.is_playing = False
            self.play_button.setText(PLAY_ICON)

    def _on_mini_video_closed(self):
        if not self.isVisible():
            self.showNormal()
            self.raise_()
            self.activateWindow()

    def _load_cover_for_current_track(self):
        if not hasattr(self, 'cover_label'):
            return

        self._update_cover_visibility()

        if self.covers_mode == "off":
            return

        if not 0 <= self.current_index < len(self.files):
            self._update_cover_placeholder()
            return

        path = self.files[self.current_index]

        if self._is_video_file(path):
            self._update_cover_placeholder()
            return

        if path in self.cover_cache:
            cached = self.cover_cache[path]
            if cached is not None:
                self._display_cover(cached)
            else:
                self._update_cover_placeholder()
            return

        self._update_cover_placeholder()

        if self.current_cover_worker is not None and self.current_cover_worker.isRunning():
            self.current_cover_worker.requestInterruption()
            self.current_cover_worker.wait(300)

        use_local = self.covers_mode in ("local", "online")
        use_online = self.covers_mode == "online"

        worker = CoverFetchWorker(path, use_local=use_local, use_online=use_online, parent=self)
        worker.found.connect(self._on_cover_loaded)
        worker.album_info.connect(self._on_cover_album_info)
        self.current_cover_worker = worker
        worker.start()

    def _on_cover_loaded(self, path, image, source):
        self.cover_cache[path] = image
        self.cover_source[path] = source
        if 0 <= self.current_index < len(self.files) and self.files[self.current_index] == path:
            self._display_cover(image)
            if source == "local":
                self.status_label.setText(self.tr("status_cover_local"))

    def _on_cover_album_info(self, path, label):
        if 0 <= self.current_index < len(self.files) and self.files[self.current_index] == path:
            self.status_label.setText(self.tr("status_cover_online").format(label))

    def _display_cover(self, image):
        if image is None or image.isNull():
            self._update_cover_placeholder()
            return
        pixmap = QPixmap.fromImage(image)
        scaled = pixmap.scaled(
            self.cover_label.width(),
            self.cover_label.height(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.cover_label.setPixmap(scaled)

    def play_track(self, index):
        if not 0 <= index < len(self.files):
            return
        path = self.files[index]
        is_video = self._is_video_file(path)

        self.media_player.stop()

        try:
            self.media_player.setSource(QUrl.fromLocalFile(path))
            self.media_player.setPlaybackRate(self.current_playback_rate)
            self.media_audio_output.setVolume(self.volume_slider.value() / 100)
            self.media_player.play()

            if is_video:
                self._switch_to_video_mode()
                self.video_status_label.setText(Path(path).name)
            else:
                self._switch_to_audio_mode()
        except Exception as error:
            self.is_playing = False
            self.is_paused = False
            self.status_label.setText(self.tr("status_error_play").format(error))
            return

        self.current_index = index
        self.playlist.setCurrentRow(index)
        self.track_label.setText(Path(path).name)
        self.position_offset_ms = 0
        self.play_started_at = time.monotonic()
        self.is_playing = True
        self.is_paused = False

        duration = self.durations.get(path)
        if duration is None:
            self.position_slider.setRange(0, 0)
            self.position_slider.setEnabled(False)
            self.duration_label.setText("--:--")
        else:
            self.position_slider.setRange(0, duration)
            self.position_slider.setEnabled(True)
            self.duration_label.setText(self.format_time(duration))

        self.current_time_label.setText("00:00")
        self.play_button.setText(PAUSE_ICON)

        self._load_cover_for_current_track()

        if not is_video and self.lyrics_search_enabled:
            self.show_transcript_for_path(path)
            name = Path(path).stem
            self.search_query_edit.setText(name.replace("_", " "))
            if self.auto_search_lyrics:
                self.auto_fetch_lyrics(path)
            else:
                self.current_caption.setText(self.tr("caption_manual"))

    def auto_fetch_lyrics(self, path):
        if not self.lyrics_search_enabled:
            return
        if path in self.transcripts:
            return
        if not self.genius_token:
            self.current_caption.setText(self.tr("caption_no_token"))
            return

        query = Path(path).stem.replace("_", " ")
        if any(w.query == query for w in self.search_workers if w.isRunning()):
            return

        duration = self.durations.get(path, 0)
        worker = GeniusSearchWorker(path, query, self.genius_token, duration, self)
        worker.progress.connect(lambda msg: self.status_label.setText(self.tr("status_lyrics_searching").format(query)))
        worker.completed.connect(self.on_search_completed)
        worker.failed.connect(self.on_search_failed)
        worker.finished.connect(lambda w=worker: self.remove_search_worker(w))

        self.search_workers.append(worker)
        self.search_button.setEnabled(False)
        worker.start()

    def toggle_playback(self):
        if self.is_playing:
            self.position_offset_ms = self.current_position_ms()
            self.media_player.pause()
            self.is_playing, self.is_paused = False, True
            self.play_button.setText(PLAY_ICON)
            if self.mini_video_window.isVisible():
                self.mini_video_window.sync_playback_state(False)
            return
        if self.is_paused:
            self.media_player.play()
            self.play_started_at = time.monotonic()
            self.is_playing, self.is_paused = True, False
            self.play_button.setText(PAUSE_ICON)
            if self.mini_video_window.isVisible():
                self.mini_video_window.sync_playback_state(True)
            return
        if not self.files:
            self.add_files()
            if not self.files:
                return
        self.play_track(self.current_index if self.current_index >= 0 else 0)

    def next_track(self):
        if self.current_index + 1 < len(self.files):
            self.play_track(self.current_index + 1)
        else:
            self.stop_playback()

    def previous_track(self):
        if self.current_position_ms() > 3000:
            self.seek_by(-10)
        elif self.current_index > 0:
            self.play_track(self.current_index - 1)

    def stop_playback(self):
        self.media_player.stop()
        self.is_playing, self.is_paused = False, False
        self.position_offset_ms = 0
        self.play_button.setText(PLAY_ICON)
        self.position_slider.setValue(0)
        self.current_time_label.setText("00:00")
        self.update_transcript_position(0)
        if self.mini_video_window.isVisible():
            self.mini_video_window.hide()
            if not self.isVisible():
                self.showNormal()
                self.raise_()
                self.activateWindow()

    def current_position_ms(self):
        if self.is_playing or self.is_paused:
            return max(0, int(self.media_player.position()))
        return self.position_offset_ms

    def seek_to(self, position_ms):
        if not 0 <= self.current_index < len(self.files): return
        if not self.is_playing and not self.is_paused: return

        duration = self.durations.get(self.files[self.current_index])
        if duration is not None:
            position_ms = min(position_ms, max(0, duration - 1))
        position_ms = max(0, int(position_ms))
        was_paused = self.is_paused

        self.media_player.setPosition(position_ms)
        self.position_offset_ms = position_ms
        self.play_started_at = time.monotonic()

        if was_paused:
            self.media_player.pause()
            self.is_playing, self.is_paused = False, True
        else:
            self.is_playing, self.is_paused = True, False

        self.current_time_label.setText(self.format_time(position_ms))
        if not self.is_video_mode:
            self.update_transcript_position(position_ms / 1000.0)

    def seek_by(self, seconds):
        if not self.is_playing and not self.is_paused: return
        current = self.current_position_ms()
        target = current + seconds * 1000
        if 0 <= self.current_index < len(self.files):
            duration = self.durations.get(self.files[self.current_index])
            if duration is not None:
                target = min(target, duration - 1)
        self.seek_to(max(0, target))

    def start_seeking(self):
        self.is_seeking = True

    def finish_seeking(self):
        self.is_seeking = False
        self.seek_to(self.position_slider.value())

    def update_playback(self):
        if self.is_playing and not self.is_seeking:
            position = self.current_position_ms()
            if self.position_slider.isEnabled():
                self.position_slider.setValue(position)
            self.current_time_label.setText(self.format_time(position))
            if not self.is_video_mode:
                self.update_transcript_position(position / 1000.0)

    def _sync_mini_video(self):
        if not self.mini_video_window.isVisible():
            return
        if not self.is_video_mode:
            return
        if self.is_playing or self.is_paused:
            self.mini_video_window.sync_position(self.current_position_ms())

    def update_visualizers(self, levels):
        self.visualizer.set_levels(levels)
        self.mini_window.set_levels(levels)

    def show_capture_error(self, message):
        self.status_label.setText(self.tr("status_capture_err").format(message))

    def start_genius_search(self):
        if not self.lyrics_search_enabled:
            return
        if self.is_video_mode:
            self.status_label.setText(self.tr("status_select_file"))
            return
        if not 0 <= self.current_index < len(self.files):
            self.status_label.setText(self.tr("status_select_file"))
            return
        path = self.files[self.current_index]

        if path in self.transcripts:
            self.show_transcript_for_path(path)
            self.status_label.setText(self.tr("status_genius_exists"))
            return

        if any(worker.isRunning() for worker in self.search_workers):
            self.status_label.setText(self.tr("status_genius_wait"))
            return

        if not self.genius_token:
            self.status_label.setText(self.tr("status_genius_token"))
            self.open_settings()
            return

        query = self.search_query_edit.text().strip()
        if not query:
            self.status_label.setText(self.tr("status_genius_query"))
            return

        duration = self.durations.get(path, 0)
        worker = GeniusSearchWorker(path, query, self.genius_token, duration, self)
        worker.progress.connect(lambda msg: self.status_label.setText(self.tr("status_lyrics_searching").format(query)))
        worker.completed.connect(self.on_search_completed)
        worker.failed.connect(self.on_search_failed)
        worker.finished.connect(lambda w=worker: self.remove_search_worker(w))

        self.search_workers.append(worker)
        self.search_button.setEnabled(False)
        worker.start()

    def remove_search_worker(self, worker):
        if worker in self.search_workers:
            self.search_workers.remove(worker)
        self.search_button.setEnabled(True)
        worker.deleteLater()

    def on_search_completed(self, path, segments):
        self.transcripts[path] = segments
        self.status_label.setText(self.tr("status_genius_found"))
        if 0 <= self.current_index < len(self.files) and self.files[self.current_index] == path:
            self.show_transcript_for_path(path)

    def on_search_failed(self, path, message):
        if 0 <= self.current_index < len(self.files) and self.files[self.current_index] == path:
            self.status_label.setText(self.tr("status_lyrics_error").format(message))

    def show_transcript_for_path(self, path):
        if not self.lyrics_search_enabled:
            return
        segments = self.transcripts.get(path)
        if not segments:
            self.active_transcript_path = None
            self.active_segment_index = -1
            self.current_caption.setText(self.tr("caption_manual"))
            self.transcript_view.clear()
            return
        self.active_transcript_path = path
        self.active_segment_index = -1
        self.current_caption.setText(self.tr("caption_loaded"))
        self.render_transcript(-1)
        self.update_transcript_position(self.current_position_ms() / 1000.0)

    def update_transcript_position(self, position_seconds):
        if not self.lyrics_search_enabled:
            return
        if not self.active_transcript_path:
            return
        segments = self.transcripts.get(self.active_transcript_path, [])
        if not segments:
            return

        starts = [segment[0] for segment in segments]
        index = bisect_right(starts, position_seconds) - 1

        if index >= 0:
            start, end, text = segments[index]
            if start <= position_seconds <= end:
                self.current_caption.setText(self.tr("caption_displayed"))
                if index != self.active_segment_index:
                    self.active_segment_index = index
                    self.render_transcript(index)
                return

        self.current_caption.setText("…")
        if self.active_segment_index != -1:
            self.active_segment_index = -1
            self.render_transcript(-1)

    def render_transcript(self, active_index):
        if not self.active_transcript_path:
            self.transcript_view.clear()
            return
        segments = self.transcripts.get(self.active_transcript_path, [])
        if not segments:
            self.transcript_view.clear()
            return

        text_color = "#202331" if self.internal_theme == "light" else "#edf0f7"
        muted_color = "#626a7d" if self.internal_theme == "light" else "#aab1c5"
        highlight_text = "#ffffff"
        accent_hex = QColor(self.accent_color).name()

        rows = []
        for index, (start, end, text) in enumerate(segments):
            timestamp = self.format_time(int(start * 1000))
            safe_text = html.escape(text).replace("\n", "<br>")
            safe_time = html.escape(timestamp)

            if index == active_index:
                rows.append(
                    f"<div id='segment-{index}' style='background-color:{accent_hex}; color:{highlight_text}; padding:8px; border-radius:5px; margin-bottom:5px;'>"
                    f"<span style='font-size:10px; color:{muted_color};'>[{safe_time}]</span><br>{safe_text}</div>"
                )
            else:
                rows.append(
                    f"<div id='segment-{index}' style='color:{text_color}; padding:8px; border-bottom:1px solid #444;'>"
                    f"<span style='font-size:10px; color:{muted_color};'>[{safe_time}]</span><br>{safe_text}</div>"
                )

        self.transcript_view.setHtml("<html><body>" + "".join(rows) + "</body></html>")
        if active_index >= 0:
            self.transcript_view.scrollToAnchor(f"segment-{active_index}")

    def toggle_mini_visualizer(self):
        if self.is_video_mode:
            if self.mini_video_window.isVisible():
                self.mini_video_window.hide()
                self.showNormal()
                self.raise_()
                self.activateWindow()
                return

            if not 0 <= self.current_index < len(self.files):
                self.status_label.setText(self.tr("status_select_video"))
                return

            path = self.files[self.current_index]
            if not self._is_video_file(path):
                self.status_label.setText(self.tr("status_not_video"))
                return

            screen = QApplication.primaryScreen()
            if screen is not None:
                area = screen.availableGeometry()
                margin = 30
                self.mini_video_window.move(
                    area.right() - self.mini_video_window.width() - margin,
                    area.bottom() - self.mini_video_window.height() - margin
                )

            position_ms = self.current_position_ms()
            self.mini_video_window.load_and_play(path, position_ms, self.current_playback_rate)
            self.mini_video_window.sync_playback_state(self.is_playing)
            self.mini_video_window.show()
            self.mini_video_window.raise_()
            self.mini_video_window.activateWindow()

            self.hide()
        else:
            if self.mini_window.isVisible():
                self.mini_window.hide()
                return

            screen = QApplication.primaryScreen()
            if screen is not None:
                area = screen.geometry()
                mini_height = 100
                self.mini_window.setFixedSize(area.width(), mini_height)
                self.mini_window.move(0, area.height() - mini_height)

            self.mini_window.show()
            self.mini_window.raise_()
            self.mini_window.activateWindow()

    def set_volume(self, value):
        self.media_audio_output.setVolume(value / 100)

    def closeEvent(self, event):
        self.timer.stop()
        self.mini_sync_timer.stop()
        self.capture_worker.set_capture_enabled(False)

        if self.capture_worker.isRunning():
            self.capture_worker.requestInterruption()
            self.capture_worker.wait(2000)

        for worker in self.search_workers:
            if worker.isRunning():
                worker.requestInterruption()
                worker.wait()

        if self.current_cover_worker is not None and self.current_cover_worker.isRunning():
            self.current_cover_worker.requestInterruption()
            self.current_cover_worker.wait(500)

        self.media_player.stop()
        self.mini_video_window.video_player.stop()
        self.mini_window.close()
        self.mini_video_window.close()
        event.accept()

    @staticmethod
    def format_time(milliseconds):
        seconds = max(0, int(milliseconds // 1000))
        minutes = seconds // 60
        secs = seconds % 60
        if minutes >= 60:
            hours = minutes // 60
            minutes = minutes % 60
            return f"{hours}:{minutes:02}:{secs:02}"
        return f"{minutes:02}:{secs:02}"


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AudioPlayer()
    if len(sys.argv) > 1:
        window.add_paths(sys.argv[1:])
    window.show()
    sys.exit(app.exec())
