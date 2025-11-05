import streamlit as st
import pandas as pd
import os
import time
import base64
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta
import json
import random

# --- Page Configuration ---
st.set_page_config(
    page_title="Crop Connect",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed"  # Mobile-first: collapsed sidebar
)

# --- Logo Functions ---
@st.cache_data
def get_base64_of_bin_file(bin_file):
    try:
        with open(bin_file, 'rb') as f:
            data = f.read()
        return base64.b64encode(data).decode()
    except FileNotFoundError:
        return None

# --- Mobile-First Custom Theme ---
def apply_custom_theme(user_type='farmer'):
    if user_type == 'buyer':
        primary_color = "#0D6EFD"
        primary_rgba = "13, 110, 253"
        grad_start, grad_end = "#0D6EFD", "#0a58ca"
    else:
        primary_color = "#28a745"
        primary_rgba = "40, 167, 69"
        grad_start, grad_end = "#28a745", "#1e7e34"

    st.markdown(f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
            @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined');
            @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded');

            /* ✅ Use Inter for regular text — exclude <span> to avoid overriding icon ligatures */
            body, p, div, input, select, textarea, button, label, h1, h2, h3, h4, h5, h6 {{
                font-family: 'Inter', sans-serif !important;
            }}

            /* ✅ Restore Material Symbol fonts to show proper icons instead of text */
            .material-icons, 
            .material-symbols-outlined, 
            .material-symbols-rounded, 
            .material-symbols-sharp {{
                font-family: 'Material Icons', 'Material Symbols Outlined', 'Material Symbols Rounded', system-ui, sans-serif !important;
                font-feature-settings: 'liga';
                font-style: normal;
                font-weight: normal;
                text-transform: none;
                letter-spacing: normal;
                white-space: nowrap;
                direction: ltr;
                line-height: 1;
            }}

            /* ✅ Hide any leftover fallback text like "keyboard_arrow_right" if it still appears */
            div:contains("keyboard_arrow_right"),
            div:contains("keyboard_arrow_left"),
            div:contains("keyboard_arrow_up"),
            div:contains("keyboard_arrow_down") {{
                display: none !important;
            }}

            .stApp {{ 
                background: linear-gradient(135deg, #0E1117 0%, #1a1d29 100%); 
                color: #FAFAFA; 
            }}

            /* Mobile-first responsive design */
            @media (max-width: 768px) {{
                .main .block-container {{ padding-top: 1rem; padding-left: 1rem; padding-right: 1rem; }}
                [data-testid="stVerticalBlock"] > [style*="flex-direction: column"] > [data-testid="stVerticalBlock"] {{ gap: 0.5rem; }}
                .stButton > button {{ font-size: 14px; padding: 0.5rem 1rem; }}
                .stMetric {{ font-size: 0.9rem; }}
                [data-testid="stMetricValue"] {{ font-size: 1.5rem !important; }}
            }}

            h1, h2, h3, h4 {{ 
                font-weight: 700 !important; 
                color: #FFFFFF !important; 
                letter-spacing: -0.5px; 
                line-height: 1.2;
            }}

            [data-testid="stSidebar"] {{ 
                background: linear-gradient(180deg, #090C10 0%, #0d1117 100%); 
                border-right: 1px solid rgba(255, 255, 255, 0.05); 
                overflow: hidden !important;
            }}

            [data-testid="collapsedControl"] {{
                background: linear-gradient(135deg, {grad_start}, {grad_end}) !important;
                border: none !important;
                border-radius: 12px !important;
                padding: 8px 12px !important;
                margin: 8px !important;
                box-shadow: 0 4px 15px rgba({primary_rgba}, 0.4) !important;
                transition: all 0.3s ease !important;
            }}
            [data-testid="collapsedControl"]:hover {{
                transform: scale(1.05) !important;
                box-shadow: 0 6px 20px rgba({primary_rgba}, 0.6) !important;
            }}
            [data-testid="collapsedControl"] svg {{
                color: white !important;
                width: 20px !important;
                height: 20px !important;
            }}

            .stButton > button {{ 
                background: linear-gradient(135deg, {grad_start} 0%, {grad_end} 100%); 
                color: white; 
                border-radius: 12px; 
                border: none; 
                padding: 0.6rem 1.2rem; 
                font-weight: 600; 
                transition: all 0.3s; 
                box-shadow: 0 4px 15px rgba({primary_rgba}, 0.3);
                width: 100%;
            }}
            .stButton > button:hover {{ 
                background: white; 
                color: {primary_color}; 
                transform: translateY(-2px); 
                box-shadow: 0 6px 25px rgba({primary_rgba}, 0.4); 
            }}

            [data-testid="stVerticalBlockBorderWrapper"] {{ 
                background: rgba(22, 27, 34, 0.6); 
                border-radius: 16px; 
                border: 1px solid rgba(255, 255, 255, 0.08); 
                padding: 1rem; 
                backdrop-filter: blur(10px); 
                transition: all 0.3s; 
                margin-bottom: 1rem;
            }}
            [data-testid="stVerticalBlockBorderWrapper"]:hover {{ 
                border-color: rgba({primary_rgba}, 0.4); 
                box-shadow: 0 8px 30px rgba({primary_rgba}, 0.15); 
                transform: translateY(-3px); 
            }}

            .kpi-card {{ 
                background: linear-gradient(135deg, rgba({primary_rgba}, 0.15), rgba({primary_rgba}, 0.05)); 
                border-radius: 16px; 
                border: 1px solid rgba({primary_rgba}, 0.2); 
                padding: 1.2rem; 
                text-align: center; 
                backdrop-filter: blur(10px); 
                transition: all 0.3s; 
                margin-bottom: 1rem;
            }}
            .kpi-card:hover {{ 
                transform: translateY(-5px); 
                box-shadow: 0 10px 40px rgba({primary_rgba}, 0.25); 
            }}
            .kpi-card h3 {{ 
                font-size: 0.8rem; 
                font-weight: 500; 
                color: #8b949e; 
                margin-bottom: 0.5rem; 
                text-transform: uppercase; 
                letter-spacing: 1px; 
            }}
            .kpi-card h2 {{ 
                font-size: 1.8rem; 
                font-weight: 700; 
                color: {primary_color}; 
                margin: 0; 
            }}

            .stTextInput > div > div > input, 
            .stNumberInput > div > div > input,
            .stSelectbox > div > div > select {{ 
                background: rgba(22, 27, 34, 0.8); 
                border: 1px solid rgba(255, 255, 255, 0.1); 
                border-radius: 10px; 
                color: #fff; 
                padding: 0.6rem 1rem;
                font-size: 16px;
            }}
            .stTextInput > div > div > input:focus, 
            .stNumberInput > div > div > input:focus {{ 
                border-color: {primary_color}; 
                box-shadow: 0 0 0 2px rgba({primary_rgba}, 0.2); 
            }}

            [data-testid="stMetricValue"] {{ 
                font-size: 1.6rem; 
                font-weight: 700; 
                color: {primary_color}; 
            }}

            ::-webkit-scrollbar {{ width: 8px; height: 8px; }}
            ::-webkit-scrollbar-track {{ background: rgba(255, 255, 255, 0.05); border-radius: 10px; }}
            ::-webkit-scrollbar-thumb {{ background: {primary_color}; border-radius: 10px; }}

            @media (max-width: 768px) {{
                .kpi-card {{ padding: 1rem; }}
                .kpi-card h2 {{ font-size: 1.5rem; }}
                [data-testid="stVerticalBlockBorderWrapper"] {{ padding: 0.8rem; }}
            }}

            .stTabs [data-baseweb="tab-list"] {{ gap: 8px; }}
            .stTabs [data-baseweb="tab"] {{
                background: rgba({primary_rgba}, 0.1);
                border-radius: 8px;
                color: white;
                border: 1px solid rgba({primary_rgba}, 0.2);
            }}
            .stTabs [data-baseweb="tab"][aria-selected="true"] {{
                background: linear-gradient(135deg, {grad_start}, {grad_end});
            }}
        </style>
    """, unsafe_allow_html=True)


# --- Enhanced Translation System ---
TRANSLATIONS = {
    'en': {
        'app_name': 'Crop Connect',
        'tagline': 'Connecting Farmers Directly with Buyers',
        'farmer': 'Farmer',
        'buyer': 'Buyer',
        'login': 'Login',
        'register': 'Register',
        'name': 'Name',
        'contact': 'Contact',
        'location': 'Location',
        'dashboard': 'Dashboard',
        'my_listings': 'My Listings',
        'list_new_product': 'List New Product',
        'ai_crop_advisor': 'AI Crop Advisor',
        'marketplace': 'Marketplace',
        'my_chats': 'My Chats',
        'my_orders': 'My Orders',
        'my_profile': 'My Profile',
        'logout': 'Logout',
        'active_listings': 'Active Listings',
        'total_value': 'Total Value',
        'crops_sold': 'Crops Sold',
        'pending_orders': 'Pending Orders',
        'total_orders': 'Total Orders',
        'active_negotiations': 'Active Negotiations',
        'completed': 'Completed',
        'total_spent': 'Total Spent',
        'weather': 'Weather',
        'trending_crops': 'Trending Crops',
        'price_trends': 'Price Trends',
        'spending_by_crop': 'Spending by Crop',
        'buy_now': 'Buy Now',
        'negotiate': 'Negotiate',
        'search': 'Search',
        'category': 'Category',
        'sort': 'Sort',
        'price': 'Price',
        'quantity': 'Quantity',
        'stock': 'Stock',
        'send_message': 'Send Message',
        'make_offer': 'Make Your Offer',
        'accept_offer': 'Accept Offer',
        'counter_offer': 'Counter Offer',
        'confirm_purchase': 'Confirm Purchase',
        'language': 'Language',
        'sales_performance': 'Sales Performance',
        'recommendations': 'Recommendations',
        'no_orders': 'No orders yet',
        'no_chats': 'No active chats',
        'no_products': 'No products found',
        'smart_contracts': 'Smart Contracts',
        'price_predictor': 'Price Predictor',
        'crop_calendar': 'Crop Calendar',
        'virtual_warehouse': 'Virtual Warehouse',
        'quality_scanner': 'Quality Scanner',
        'logistics_tracker': 'Logistics Tracker',
        'blockchain_verify': 'Blockchain Verify',
        'ai_quality_check': 'AI Quality Check',
        'daily_sales_revenue': 'Daily Sales Revenue',
        'sales_distribution': 'Sales Distribution by Category',
        'revenue_by_category': 'Revenue by Category',
        'quantity_by_category': 'Quantity Sold by Category',
        'monthly_revenue': 'Monthly Revenue Growth',
        'top_products': 'Top Performing Products',
        'product_sales_dist': 'Product Sales Distribution',
        'customer_analysis': 'Customer Analysis',
        'revenue_by_buyers': 'Revenue by Top Buyers',
        'order_status': 'Order Status Distribution',
        'statistical_analysis': 'Statistical Analysis',
        'avg_order_value': 'Avg Order Value',
        'sales_volume': 'Sales Volume',
        'time_performance': 'Time-Based Performance',
        'sales_by_day': 'Sales by Day of Week',
        'orders_by_hour': 'Orders by Hour of Day',
    },
    'hi': {
        'app_name': 'Crop Connect',
        'tagline': 'किसानों को खरीदारों से सीधे जोड़ना',
        'farmer': 'किसान',
        'buyer': 'खरीदार',
        'login': 'लॉगिन',
        'register': 'पंजीकरण',
        'name': 'नाम',
        'contact': 'संपर्क',
        'location': 'स्थान',
        'dashboard': 'डैशबोर्ड',
        'my_listings': 'मेरी लिस्टिंग',
        'list_new_product': 'नया उत्पाद सूचीबद्ध करें',
        'ai_crop_advisor': 'एआई फसल सलाहकार',
        'marketplace': 'बाज़ार',
        'my_chats': 'मेरी चैट',
        'my_orders': 'मेरे आदेश',
        'my_profile': 'मेरी प्रोफ़ाइल',
        'logout': 'लॉगआउट',
        'active_listings': 'सक्रिय लिस्टिंग',
        'total_value': 'कुल मूल्य',
        'crops_sold': 'बेची गई फसलें',
        'pending_orders': 'लंबित आदेश',
        'total_orders': 'कुल आदेश',
        'active_negotiations': 'सक्रिय बातचीत',
        'completed': 'पूर्ण',
        'total_spent': 'कुल खर्च',
        'weather': 'मौसम',
        'trending_crops': 'ट्रेंडिंग फसलें',
        'price_trends': 'मूल्य रुझान',
        'spending_by_crop': 'फसल द्वारा खर्च',
        'buy_now': 'अभी खरीदें',
        'negotiate': 'बातचीत',
        'search': 'खोज',
        'category': 'श्रेणी',
        'sort': 'क्रमबद्ध करें',
        'price': 'मूल्य',
        'quantity': 'मात्रा',
        'stock': 'स्टॉक',
        'send_message': 'संदेश भेजें',
        'make_offer': 'अपना प्रस्ताव दें',
        'accept_offer': 'प्रस्ताव स्वीकार करें',
        'counter_offer': 'काउंटर ऑफर',
        'confirm_purchase': 'खरीद की पुष्टि करें',
        'language': 'भाषा',
        'sales_performance': 'बिक्री प्रदर्शन',
        'recommendations': 'सिफारिशें',
        'no_orders': 'अभी तक कोई आदेश नहीं',
        'no_chats': 'कोई सक्रिय चैट नहीं',
        'no_products': 'कोई उत्पाद नहीं मिला',
        'smart_contracts': 'स्मार्ट कॉन्ट्रैक्ट',
        'price_predictor': 'मूल्य भविष्यवाणी',
        'crop_calendar': 'फसल कैलेंडर',
        'virtual_warehouse': 'वर्चुअल गोदाम',
        'quality_scanner': 'गुणवत्ता स्कैनर',
        'logistics_tracker': 'लॉजिस्टिक्स ट्रैकर',
        'blockchain_verify': 'ब्लॉकचेन सत्यापन',
        'ai_quality_check': 'एआई गुणवत्ता जांच',
        'daily_sales_revenue': 'दैनिक बिक्री राजस्व',
        'sales_distribution': 'श्रेणी के अनुसार बिक्री वितरण',
        'revenue_by_category': 'श्रेणी के अनुसार राजस्व',
        'quantity_by_category': 'श्रेणी के अनुसार बेची गई मात्रा',
        'monthly_revenue': 'मासिक राजस्व वृद्धि',
        'top_products': 'शीर्ष प्रदर्शन करने वाले उत्पाद',
        'product_sales_dist': 'उत्पाद बिक्री वितरण',
        'customer_analysis': 'ग्राहक विश्लेषण',
        'revenue_by_buyers': 'शीर्ष खरीदारों द्वारा राजस्व',
        'order_status': 'आदेश स्थिति वितरण',
        'statistical_analysis': 'सांख्यिकीय विश्लेषण',
        'avg_order_value': 'औसत आदेश मूल्य',
        'sales_volume': 'बिक्री मात्रा',
        'time_performance': 'समय-आधारित प्रदर्शन',
        'sales_by_day': 'सप्ताह के दिन के अनुसार बिक्री',
        'orders_by_hour': 'घंटे के अनुसार आदेश',
    },
    'mr': {
        'app_name': 'Crop Connect',
        'tagline': 'शेतकऱ्यांना खरेदीदारांशी थेट जोडणे',
        'farmer': 'शेतकरी',
        'buyer': 'खरेदीदार',
        'login': 'लॉगिन',
        'register': 'नोंदणी',
        'name': 'नाव',
        'contact': 'संपर्क',
        'location': 'स्थान',
        'dashboard': 'डॅशबोर्ड',
        'my_listings': 'माझी यादी',
        'list_new_product': 'नवीन उत्पादन सूचीबद्ध करा',
        'ai_crop_advisor': 'एआय पीक सल्लागार',
        'marketplace': 'बाजारपेठ',
        'my_chats': 'माझे चॅट',
        'my_orders': 'माझे ऑर्डर',
        'my_profile': 'माझे प्रोफाइल',
        'logout': 'लॉगआउट',
        'active_listings': 'सक्रिय यादी',
        'total_value': 'एकूण मूल्य',
        'crops_sold': 'विकलेली पिके',
        'pending_orders': 'प्रलंबित ऑर्डर',
        'total_orders': 'एकूण ऑर्डर',
        'active_negotiations': 'सक्रिय वाटाघाटी',
        'completed': 'पूर्ण',
        'total_spent': 'एकूण खर्च',
        'weather': 'हवामान',
        'trending_crops': 'ट्रेंडिंग पिके',
        'price_trends': 'किंमत ट्रेंड',
        'spending_by_crop': 'पिकांनुसार खर्च',
        'buy_now': 'आता खरेदी करा',
        'negotiate': 'वाटाघाटी',
        'search': 'शोधा',
        'category': 'श्रेणी',
        'sort': 'क्रमवारी',
        'price': 'किंमत',
        'quantity': 'प्रमाण',
        'stock': 'स्टॉक',
        'send_message': 'संदेश पाठवा',
        'make_offer': 'तुमची ऑफर द्या',
        'accept_offer': 'ऑफर स्वीकारा',
        'counter_offer': 'काउंटर ऑफर',
        'confirm_purchase': 'खरेदीची पुष्टी करा',
        'language': 'भाषा',
        'sales_performance': 'विक्री कामगिरी',
        'recommendations': 'शिफारसी',
        'no_orders': 'अद्याप ऑर्डर नाहीत',
        'no_chats': 'सक्रिय चॅट नाहीत',
        'no_products': 'उत्पादने आढळली नाहीत',
        'smart_contracts': 'स्मार्ट कॉन्ट्रॅक्ट',
        'price_predictor': 'किंमत अंदाज',
        'crop_calendar': 'पीक कॅलेंडर',
        'virtual_warehouse': 'आभासी गोदाम',
        'quality_scanner': 'गुणवत्ता स्कॅनर',
        'logistics_tracker': 'लॉजिस्टिक्स ट्रॅकर',
        'blockchain_verify': 'ब्लॉकचेन पडताळणी',
        'ai_quality_check': 'एआई गुणवत्ता तपासणी',
        'daily_sales_revenue': 'दैनंदिन विक्री महसूल',
        'sales_distribution': 'श्रेणीनुसार विक्री वितरण',
        'revenue_by_category': 'श्रेणीनुसार महसूल',
        'quantity_by_category': 'श्रेणीनुसार विकलेले प्रमाण',
        'monthly_revenue': 'मासिक महसूल वाढ',
        'top_products': 'सर्वोत्तम कामगिरी करणारी उत्पादने',
        'product_sales_dist': 'उत्पादन विक्री वितरण',
        'customer_analysis': 'ग्राहक विश्लेषण',
        'revenue_by_buyers': 'शीर्ष खरेदीदारांकडून महसूल',
        'order_status': 'ऑर्डर स्थिती वितरण',
        'statistical_analysis': 'सांख्यिकीय विश्लेषण',
        'avg_order_value': 'सरासरी ऑर्डर मूल्य',
        'sales_volume': 'विक्री प्रमाण',
        'time_performance': 'वेळ-आधारित कामगिरी',
        'sales_by_day': 'आठवड्याच्या दिवसानुसार विक्री',
        'orders_by_hour': 'तासानुसार ऑर्डर',
    }
}

def t(key):
    """Translation helper function"""
    lang = st.session_state.get('language', 'en')
    return TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)

# --- Enhanced Data Models ---
FERTILIZER_SCHEDULES = {
    "Cotton": [{"day": "0-5 (Sowing)", "fertilizer": "DAP & Potash", "quantity_per_acre": 50, "unit": "kg"}, {"day": "30-35", "fertilizer": "Urea", "quantity_per_acre": 45, "unit": "kg"}, {"day": "60-65 (Flowering)", "fertilizer": "Urea", "quantity_per_acre": 45, "unit": "kg"}, {"day": "90", "fertilizer": "Micro-nutrients Spray", "quantity_per_acre": 1, "unit": "Litre"}],
    "Wheat": [{"day": "0-5 (Sowing)", "fertilizer": "DAP & Potash", "quantity_per_acre": 50, "unit": "kg"}, {"day": "20-25 (CRI Stage)", "fertilizer": "Urea", "quantity_per_acre": 55, "unit": "kg"}, {"day": "50-55", "fertilizer": "Urea", "quantity_per_acre": 55, "unit": "kg"}, {"day": "70-75 (Flowering)", "fertilizer": "Zinc Sulphate Spray", "quantity_per_acre": 0.5, "unit": "kg"}],
    "Millets": [{"day": "0-5 (Sowing)", "fertilizer": "FYM", "quantity_per_acre": 4000, "unit": "kg"}, {"day": "20-25", "fertilizer": "Urea", "quantity_per_acre": 20, "unit": "kg"}, {"day": "40-45", "fertilizer": "Urea", "quantity_per_acre": 20, "unit": "kg"}],
    "Onion": [{"day": "0 (Transplanting)", "fertilizer": "DAP & Potash", "quantity_per_acre": 40, "unit": "kg"}, {"day": "30", "fertilizer": "Urea", "quantity_per_acre": 40, "unit": "kg"}, {"day": "45", "fertilizer": "Sulphur", "quantity_per_acre": 20, "unit": "kg"}, {"day": "60", "fertilizer": "Potassium Nitrate Spray", "quantity_per_acre": 1, "unit": "Litre"}],
    "Sugarcane": [{"day": "0 (Planting)", "fertilizer": "SSP & Potash", "quantity_per_acre": 150, "unit": "kg"}, {"day": "45", "fertilizer": "Urea", "quantity_per_acre": 80, "unit": "kg"}, {"day": "90", "fertilizer": "Urea", "quantity_per_acre": 80, "unit": "kg"}, {"day": "120", "fertilizer": "Potash", "quantity_per_acre": 40, "unit": "kg"}]
}

# Price prediction data (simulated AI)
PRICE_PREDICTIONS = {
    "Onion": {"current": 25, "next_week": 28, "next_month": 32, "trend": "up"},
    "Tomato": {"current": 20, "next_week": 18, "next_month": 22, "trend": "stable"},
    "Potato": {"current": 15, "next_week": 16, "next_month": 14, "trend": "down"},
    "Rice": {"current": 22, "next_week": 23, "next_month": 25, "trend": "up"},
    "Cotton": {"current": 45, "next_week": 47, "next_month": 50, "trend": "up"},
    "Sugarcane": {"current": 35, "next_week": 34, "next_month": 38, "trend": "stable"}
}

# Quality scoring system
QUALITY_SCORES = {
    "Excellent": {"score": 95, "color": "#28a745", "premium": 1.2},
    "Good": {"score": 85, "color": "#ffc107", "premium": 1.1},
    "Average": {"score": 75, "color": "#fd7e14", "premium": 1.0},
    "Below Average": {"score": 60, "color": "#dc3545", "premium": 0.9}
}

FARMERS_CSV, BUYERS_CSV, PRODUCTS_CSV, ORDERS_CSV, CHATS_CSV = "farmers.csv", "buyers.csv", "products.csv", "orders.csv", "chats.csv"
CONTRACTS_CSV, WAREHOUSE_CSV = "contracts.csv", "warehouse.csv"

FARMER_COLS, BUYER_COLS = ["id", "name", "contact", "location"], ["id", "name", "contact", "location"]
PRODUCT_COLS = ["id", "farmer_id", "product_name", "category", "price", "quantity", "image_path", "status", "quality_score", "harvest_date"]
ORDER_COLS = ["order_id", "product_id", "buyer_id", "farmer_id", "quantity", "final_price", "status", "timestamp", "delivery_date", "contract_id"]
CHAT_COLS = ["chat_id", "product_id", "buyer_id", "farmer_id", "sender_type", "message", "is_offer", "offer_price", "requested_quantity", "negotiation_status", "timestamp"]
CONTRACT_COLS = ["contract_id", "buyer_id", "farmer_id", "product_id", "terms", "status", "created_date", "blockchain_hash"]
WAREHOUSE_COLS = ["warehouse_id", "farmer_id", "product_id", "quantity", "storage_date", "temperature", "humidity", "quality_score"]

def initialize_csv(filepath, columns):
    if not os.path.exists(filepath) or os.path.getsize(filepath) == 0:
        pd.DataFrame(columns=columns).to_csv(filepath, index=False)

def read_csv_robust(filepath, columns):
    try:
        initialize_csv(filepath, columns)
        df = pd.read_csv(filepath)
        if not all(col in df.columns for col in columns):
            raise ValueError("Column mismatch")
        return df
    except Exception:
        backup = f"{filepath}.bak_{int(time.time())}"
        if os.path.exists(filepath):
            os.rename(filepath, backup)
        pd.DataFrame(columns=columns).to_csv(filepath, index=False)
        return pd.read_csv(filepath)

def initialize_data():
    for csv, cols in [(FARMERS_CSV, FARMER_COLS), (BUYERS_CSV, BUYER_COLS), (PRODUCTS_CSV, PRODUCT_COLS), (ORDERS_CSV, ORDER_COLS), (CHATS_CSV, CHAT_COLS), (CONTRACTS_CSV, CONTRACT_COLS), (WAREHOUSE_CSV, WAREHOUSE_COLS)]:
        initialize_csv(csv, cols)

def get_users_data(user_type):
    return read_csv_robust(FARMERS_CSV if user_type == 'farmer' else BUYERS_CSV, FARMER_COLS if user_type == 'farmer' else BUYER_COLS)

def add_user(user_type, name, contact, location):
    df = get_users_data(user_type)
    if not df[df['contact'].astype(str) == str(contact)].empty:
        return False, "Contact already registered."
    new_id = (int(df['id'].max()) + 1) if not df.empty and df['id'].notna().any() else 1
    pd.DataFrame([{"id": new_id, "name": name, "contact": contact, "location": location}]).to_csv(FARMERS_CSV if user_type == 'farmer' else BUYERS_CSV, mode='a', header=False, index=False)
    st.cache_data.clear()
    return True, "Registration successful!"

def validate_login(user_type, name, contact):
    users = get_users_data(user_type)
    user = users[(users['name'] == name) & (users['contact'].astype(str) == str(contact))]
    return user.iloc[0].to_dict() if not user.empty else None

def get_products_data():
    return read_csv_robust(PRODUCTS_CSV, PRODUCT_COLS)

def add_product(farmer_id, name, category, price, quantity, image, quality_score="Good"):
    products_df = get_products_data()
    new_id = (int(products_df['id'].max()) + 1) if not products_df.empty else 1
    os.makedirs("uploads", exist_ok=True)
    image_path = os.path.join("uploads", f"{new_id}_{image.name}")
    with open(image_path, "wb") as f:
        f.write(image.getbuffer())
    
    harvest_date = datetime.now().strftime("%Y-%m-%d")
    pd.DataFrame([{
        "id": int(new_id), 
        "farmer_id": farmer_id, 
        "product_name": name, 
        "category": category, 
        "price": price, 
        "quantity": quantity, 
        "image_path": image_path, 
        "status": "Available",
        "quality_score": quality_score,
        "harvest_date": harvest_date
    }]).to_csv(PRODUCTS_CSV, mode='a', header=False, index=False)
    st.cache_data.clear()

def finalize_sale(product_id, buyer_id, farmer_id, quantity, price, contract_id=None):
    """Finalize a sale and update inventory robustly (handles type coercion and edge cases)."""
    try:
        # Attempt to convert all inputs to their required types.
        # Using int(float()) is a robust way to handle numbers that might be strings or floats (e.g., "1.0")
        product_id = int(float(product_id))
        buyer_id = int(float(buyer_id))
        farmer_id = int(float(farmer_id))
        quantity = float(quantity)
        price = float(price)
    except (ValueError, TypeError) as e:
        # ✅ NEW: If conversion fails, show a detailed error instead of failing silently
        st.error(f"Purchase failed due to a data type error. Please check the CSV data for this product.")
        st.error(f"Error details: {e}")
        # Log the problematic data for debugging
        st.json({
            "ACTION": "FINALIZE_SALE_FAILED",
            "product_id": {"value": str(product_id), "type": str(type(product_id))},
            "buyer_id": {"value": str(buyer_id), "type": str(type(buyer_id))},
            "farmer_id": {"value": str(farmer_id), "type": str(type(farmer_id))},
            "quantity": {"value": str(quantity), "type": str(type(quantity))},
            "price": {"value": str(price), "type": str(type(price))},
        })
        return # Stop execution

    if quantity <= 0:
        st.warning("Quantity must be greater than zero.")
        return

    orders_df = read_csv_robust(ORDERS_CSV, ORDER_COLS)
    new_order_id = (int(orders_df['order_id'].max()) + 1) if not orders_df.empty else 1

    delivery_date = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d")

    # Append order record
    pd.DataFrame([
        {
            "order_id": new_order_id,
            "product_id": product_id,
            "buyer_id": buyer_id,
            "farmer_id": farmer_id,
            "quantity": quantity,
            "final_price": price,
            "status": "Completed",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "delivery_date": delivery_date,
            "contract_id": contract_id or ""
        }
    ]).to_csv(ORDERS_CSV, mode='a', header=False, index=False)

    # Update product quantity safely
    products_df = get_products_data()
    # Ensure numeric dtypes for comparison and arithmetic
    if 'id' in products_df.columns:
        products_df['id'] = pd.to_numeric(products_df['id'], errors='coerce')
    if 'quantity' in products_df.columns:
        products_df['quantity'] = pd.to_numeric(products_df['quantity'], errors='coerce').fillna(0)

    mask = products_df['id'] == product_id
    if not mask.any():
        return

    current_qty = float(products_df.loc[mask, 'quantity'].iloc[0])
    new_qty = current_qty - quantity

    if new_qty <= 0:
        products_df.loc[mask, 'status'] = 'Sold'
        products_df.loc[mask, 'quantity'] = 0
    else:
        products_df.loc[mask, 'quantity'] = new_qty

    products_df.to_csv(PRODUCTS_CSV, index=False)
    st.cache_data.clear()
    
    # ✅ NEW: Add success message and rerun here
    st.success(f"🎉 Purchase successful! You bought {quantity} kg for ₹{quantity * price:,.2f}")
    if 'buy_now_product' in st.session_state:
        del st.session_state.buy_now_product
    time.sleep(1)
    st.rerun()

def add_chat_message(product_id, buyer_id, farmer_id, sender_type, message, is_offer=False, offer_price=None, requested_quantity=None, negotiation_status='ongoing'):
    chats_df = read_csv_robust(CHATS_CSV, CHAT_COLS)
    new_chat_id = (int(chats_df['chat_id'].max()) + 1) if not chats_df.empty else 1
    pd.DataFrame([{
        "chat_id": new_chat_id, 
        "product_id": product_id, 
        "buyer_id": buyer_id, 
        "farmer_id": farmer_id, 
        "sender_type": sender_type, 
        "message": message, 
        "is_offer": is_offer, 
        "offer_price": offer_price, 
        "requested_quantity": requested_quantity, 
        "negotiation_status": negotiation_status, 
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }]).to_csv(CHATS_CSV, mode='a', header=False, index=False)
    st.cache_data.clear()

def create_smart_contract(buyer_id, farmer_id, product_id, terms):
    contracts_df = read_csv_robust(CONTRACTS_CSV, CONTRACT_COLS)
    new_contract_id = (int(contracts_df['contract_id'].max()) + 1) if not contracts_df.empty else 1
    
    # Simulate blockchain hash
    blockchain_hash = f"0x{hash(f'{buyer_id}{farmer_id}{product_id}{int(time.time())}')}".replace('-', '')[:42]
    
    pd.DataFrame([{
        "contract_id": new_contract_id,
        "buyer_id": buyer_id,
        "farmer_id": farmer_id,
        "product_id": product_id,
        "terms": terms,
        "status": "Active",
        "created_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "blockchain_hash": blockchain_hash
    }]).to_csv(CONTRACTS_CSV, mode='a', header=False, index=False)
    
    return new_contract_id, blockchain_hash

def add_to_virtual_warehouse(farmer_id, product_id, quantity):
    warehouse_df = read_csv_robust(WAREHOUSE_CSV, WAREHOUSE_COLS)
    new_warehouse_id = (int(warehouse_df['warehouse_id'].max()) + 1) if not warehouse_df.empty else 1
    
    # Simulate IoT sensor data
    temperature = random.uniform(10, 25)
    humidity = random.uniform(45, 75)
    quality_score = random.choice(["Excellent", "Good", "Average"])
    
    pd.DataFrame([{
        "warehouse_id": new_warehouse_id,
        "farmer_id": farmer_id,
        "product_id": product_id,
        "quantity": quantity,
        "storage_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "temperature": temperature,
        "humidity": humidity,
        "quality_score": quality_score
    }]).to_csv(WAREHOUSE_CSV, mode='a', header=False, index=False)
    
    return new_warehouse_id

# --- Mobile-Optimized UI Components ---
def render_mobile_header():
    """Mobile-first header with collapsible navigation"""
    logo = get_base64_of_bin_file('Crop Connect-Photoroom.png')
    color = "#0D6EFD" if st.session_state.user_type == 'buyer' else "#28a745"
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        # Mobile menu button is handled by Streamlit automatically
        pass
    
    with col2:
        if logo:
            st.markdown(f'''
            <div style="text-align: center;">
                <img src="data:image/png;base64,{logo}" width="40" style="vertical-align: middle;">
                <span style="font-size: 1.5rem; font-weight: 700; color: {color}; margin-left: 10px; vertical-align: middle;">
                    {t("app_name")}
                </span>
            </div>
            ''', unsafe_allow_html=True)
        else:
            st.markdown(f'<h2 style="text-align: center; color: {color};">{t("app_name")}</h2>', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
        <div style="text-align: right; font-size: 0.9rem;">
            <div style="color: #8b949e;">Welcome</div>
            <div style="color: white; font-weight: 600;">{st.session_state.user_info["name"][:8]}...</div>
        </div>
        ''', unsafe_allow_html=True)

def render_login_page():
    """Mobile-optimized login page"""
    logo = get_base64_of_bin_file('Crop Connect-Photoroom.png')
    if logo:
        st.markdown(f'''
        <div style="text-align: center; margin-bottom: 2rem;">
            <img src="data:image/png;base64,{logo}" width="100">
            <h1 style="margin-top: 1rem; font-size: 2rem;">{t("app_name")}</h1>
            <p style="color: #8b949e; font-size: 1rem;">{t("tagline")}</p>
        </div>
        ''', unsafe_allow_html=True)
    
    if 'register_mode' not in st.session_state:
        st.session_state.register_mode = False
    if 'login_user_type' not in st.session_state:
        st.session_state.login_user_type = "Farmer"
    if 'language' not in st.session_state:
        st.session_state.language = 'en'
    
    # User type selection with better mobile layout
    st.markdown("### Choose Your Role")
    col1, col2 = st.columns(2)
    with col1:
        if st.button(f"👨‍🌾 {t('farmer')}", use_container_width=True, 
                    type="primary" if st.session_state.login_user_type == "Farmer" else "secondary"):
            st.session_state.login_user_type = "Farmer"
            st.rerun()
    with col2:
        if st.button(f"🏪 {t('buyer')}", use_container_width=True, 
                    type="primary" if st.session_state.login_user_type == "Buyer" else "secondary"):
            st.session_state.login_user_type = "Buyer"
            st.rerun()
    
    st.markdown("---")
    
    # Login/Register forms
    with st.container():
        if not st.session_state.register_mode:
            st.subheader(f"🔐 {t(st.session_state.login_user_type.lower())} {t('login')}")
            with st.form("login_form"):
                name = st.text_input(t('name'), placeholder=f"Enter your {t('name').lower()}")
                contact = st.text_input(t('contact'), type="password", placeholder=f"Enter your {t('contact').lower()}")
                
                col1, col2 = st.columns(2)
                login_btn = col1.form_submit_button(t('login'), type="primary", use_container_width=True)
                register_btn = col2.form_submit_button(t('register'), use_container_width=True)
                
                if login_btn:
                    user = validate_login(st.session_state.login_user_type.lower(), name, contact)
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.user_info = user
                        st.session_state.user_type = st.session_state.login_user_type.lower()
                        st.success(f"{t('login')} successful!")
                        time.sleep(0.5)
                        st.rerun()
                    else:
                        st.error("Invalid credentials.")
                
                if register_btn:
                    st.session_state.register_mode = True
                    st.rerun()
        else:
            st.subheader(f"📝 {t('register')} {t(st.session_state.login_user_type.lower())}")
            with st.form("register_form"):
                reg_name = st.text_input(t('name'), placeholder="e.g., Ramesh Kumar")
                reg_contact = st.text_input(t('contact'), placeholder="e.g., 9876543210")
                reg_location = st.text_input(t('location'), placeholder="e.g., Pune")
                
                col1, col2 = st.columns(2)
                register_submit = col1.form_submit_button(t('register'), type="primary", use_container_width=True)
                back_btn = col2.form_submit_button("Back", use_container_width=True)
                
                if register_submit and reg_name and reg_contact and reg_location:
                    success, message = add_user(st.session_state.login_user_type.lower(), reg_name, reg_contact, reg_location)
                    if success:
                        st.success(message + " Logging you in...")
                        time.sleep(1)
                        user = validate_login(st.session_state.login_user_type.lower(), reg_name, reg_contact)
                        st.session_state.logged_in = True
                        st.session_state.user_info = user
                        st.session_state.user_type = st.session_state.login_user_type.lower()
                        st.rerun()
                    else:
                        st.error(message)
                elif register_submit:
                    st.warning("Please fill all fields.")
                
                if back_btn:
                    st.session_state.register_mode = False
                    st.rerun()

def render_mobile_sidebar():
    """Mobile-optimized sidebar with touch-friendly navigation"""
    user_type = st.session_state.user_type
    
    with st.sidebar:
        # User profile section
        st.markdown(f"""
        <div style="text-align: center; padding: 1rem; background: rgba(40, 167, 69, 0.1); border-radius: 10px; margin-bottom: 1rem;">
            <h3 style="margin: 0; color: #28a745;">👤 {st.session_state.user_info['name']}</h3>
            <p style="margin: 0; color: #8b949e; font-size: 0.9rem;">{t(user_type).title()}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Language selector
        st.markdown("**🌐 Language**")
        lang_options = {'English': 'en', 'हिंदी': 'hi', 'मराठी': 'mr'}
        selected_lang = st.selectbox(
            "Select Language",
            options=list(lang_options.keys()),
            index=list(lang_options.values()).index(st.session_state.get('language', 'en')),
            label_visibility="collapsed"
        )
        if lang_options[selected_lang] != st.session_state.get('language', 'en'):
            st.session_state.language = lang_options[selected_lang]
            st.rerun()
        
        st.markdown("---")
        
        # Navigation menu
        if st.button(f"🏠 {t('dashboard')}", use_container_width=True, key="nav_dashboard"):
            st.session_state.page = "Dashboard"
            st.session_state.chat_view = None
            st.rerun()
        
        if user_type == 'farmer':
            if st.button(f"📝 {t('my_listings')}", use_container_width=True, key="nav_listings"):
                st.session_state.page = "My Listings"
                st.session_state.chat_view = None
                st.rerun()
            
            if st.button(f"➕ {t('list_new_product')}", use_container_width=True, key="nav_new_product"):
                st.session_state.page = "List New Product"
                st.session_state.chat_view = None
                st.rerun()
            
            if st.button(f"🤖 {t('ai_crop_advisor')}", use_container_width=True, key="nav_crop_advisor"):
                st.session_state.page = "AI Crop Advisor"
                st.session_state.chat_view = None
                st.rerun()
            
            if st.button(f"🏪 {t('virtual_warehouse')}", use_container_width=True, key="nav_warehouse"):
                st.session_state.page = "Virtual Warehouse"
                st.session_state.chat_view = None
                st.rerun()
            
            if st.button(f"📊 {t('price_predictor')}", use_container_width=True, key="nav_price_predictor"):
                st.session_state.page = "Price Predictor"
                st.session_state.chat_view = None
                st.rerun()
        else:
            if st.button(f"🏪 {t('marketplace')}", use_container_width=True, key="nav_marketplace"):
                st.session_state.page = "Marketplace"
                st.session_state.chat_view = None
                st.rerun()
            
            if st.button(f"🔍 {t('quality_scanner')}", use_container_width=True, key="nav_quality_scanner"):
                st.session_state.page = "Quality Scanner"
                st.session_state.chat_view = None
                st.rerun()
            
            if st.button(f"📜 {t('smart_contracts')}", use_container_width=True, key="nav_contracts"):
                st.session_state.page = "Smart Contracts"
                st.session_state.chat_view = None
                st.rerun()
        
        if st.button(f"💬 {t('my_chats')}", use_container_width=True, key="nav_chats"):
            st.session_state.page = "My Chats"
            st.session_state.chat_view = None
            st.rerun()
        
        if st.button(f"📋 {t('my_orders')}", use_container_width=True, key="nav_orders"):
            st.session_state.page = "My Orders"
            st.session_state.chat_view = None
            st.rerun()
        
        st.markdown("---")
        
        # Profile info
        with st.expander("👤 Profile Info"):
            st.write(f"**{t('name')}:** {st.session_state.user_info['name']}")
            st.write(f"**{t('contact')}:** {st.session_state.user_info['contact']}")
            st.write(f"**{t('location')}:** {st.session_state.user_info['location']}")
        
        if st.button(f"🚪 {t('logout')}", use_container_width=True, type="primary", key="nav_logout"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

def render_mobile_dashboard(user_id, user_type):
    """Mobile-optimized dashboard with responsive KPI cards"""
    if user_type == 'farmer':
        st.title(f"👨‍🌾 {t('farmer')} {t('dashboard')}")
        
        my_listings = get_products_data()
        my_listings = my_listings[my_listings['farmer_id'] == user_id] if not my_listings.empty else pd.DataFrame()
        
        orders_df = read_csv_robust(ORDERS_CSV, ORDER_COLS)
        my_orders = orders_df[orders_df['farmer_id'] == user_id] if not orders_df.empty else pd.DataFrame()
        
        # Mobile-friendly KPI layout (2x2 grid)
        col1, col2 = st.columns(2)
        with col1:
            active = len(my_listings[my_listings['status'] == 'Available']) if not my_listings.empty else 0
            st.markdown(f'<div class="kpi-card"><h3>{t("active_listings")}</h3><h2>{active}</h2></div>', unsafe_allow_html=True)
            
            sold = len(my_listings[my_listings['status'] == 'Sold']) if not my_listings.empty else 0
            st.markdown(f'<div class="kpi-card"><h3>{t("crops_sold")}</h3><h2>{sold}</h2></div>', unsafe_allow_html=True)
        
        with col2:
            total_value = (my_listings['price'] * my_listings['quantity']).sum() if not my_listings.empty else 0
            st.markdown(f'<div class="kpi-card"><h3>{t("total_value")}</h3><h2>₹{total_value:,.0f}</h2></div>', unsafe_allow_html=True)
            
            pending = len(my_orders[my_orders['status'] == 'Pending']) if not my_orders.empty else 0
            st.markdown(f'<div class="kpi-card"><h3>{t("pending_orders")}</h3><h2>{pending}</h2></div>', unsafe_allow_html=True)
        
        # Mobile-optimized charts
        st.markdown("### 📊 Quick Insights")
        
        tab1, tab2, tab3 = st.tabs(["📈 Sales", "🌤️ Weather", "💡 Tips"])
        
        with tab1:
            if not my_orders.empty and 'timestamp' in my_orders.columns:
                my_orders['date'] = pd.to_datetime(my_orders['timestamp']).dt.date
                my_orders['month'] = pd.to_datetime(my_orders['timestamp']).dt.to_period('M').astype(str)
                
                # Daily Sales Line Chart
                st.markdown(f"#### 📈 {t('daily_sales_revenue')}")
                daily_sales = my_orders.groupby('date').apply(lambda x: (x['quantity'] * x['final_price']).sum()).reset_index()
                daily_sales.columns = ['Date', 'Sales']
                if len(daily_sales) > 0:
                    fig_daily = px.line(daily_sales, x='Date', y='Sales', 
                                       title='Daily Sales Trend',
                                       labels={'Sales': 'Revenue (₹)'})
                    fig_daily.update_traces(line_color='#28a745', line_width=3)
                    fig_daily.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color="white",
                        height=300
                    )
                    st.plotly_chart(fig_daily, use_container_width=True)
                    
                    # Sales by Product Category - PIE CHART
                    st.markdown(f"#### 🌾 {t('sales_distribution')}")
                    products_df = get_products_data()
                    orders_with_products = pd.merge(my_orders, products_df[['id', 'category', 'product_name']], 
                                                   left_on='product_id', right_on='id', how='left')
                    
                    category_sales = orders_with_products.groupby('category').agg({
                        'quantity': 'sum',
                        'final_price': lambda x: (orders_with_products.loc[x.index, 'quantity'] * x).sum()
                    }).reset_index()
                    category_sales.columns = ['Category', 'Total Quantity (kg)', 'Revenue (₹)']
                    
                    # Pie Chart for Revenue Distribution
                    fig_pie = px.pie(category_sales, values='Revenue (₹)', names='Category',
                                    title='Revenue Distribution by Category',
                                    color_discrete_sequence=px.colors.sequential.Greens_r,
                                    hole=0.4)  # Donut chart
                    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                    fig_pie.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color="white",
                        height=400,
                        showlegend=True,
                        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
                    )
                    st.plotly_chart(fig_pie, use_container_width=True)
                    
                    # Bar Chart for Quantity Comparison
                    col1, col2 = st.columns(2)
                    with col1:
                        fig_cat_bar = px.bar(category_sales, x='Category', y='Revenue (₹)',
                                        title='Revenue by Category',
                                        color='Revenue (₹)',
                                        color_continuous_scale=['#1e7e34', '#28a745', '#5cb85c'])
                        fig_cat_bar.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color="white",
                            height=300,
                            showlegend=False
                        )
                        st.plotly_chart(fig_cat_bar, use_container_width=True)
                    
                    with col2:
                        fig_qty_bar = px.bar(category_sales, x='Category', y='Total Quantity (kg)',
                                        title='Quantity Sold by Category',
                                        color='Total Quantity (kg)',
                                        color_continuous_scale=['#1e7e34', '#28a745', '#5cb85c'])
                        fig_qty_bar.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color="white",
                            height=300,
                            showlegend=False
                        )
                        st.plotly_chart(fig_qty_bar, use_container_width=True)
                    
                    # Monthly Revenue Trend
                    st.markdown(f"#### 📊 {t('monthly_revenue')}")
                    monthly_sales = my_orders.groupby('month').apply(lambda x: (x['quantity'] * x['final_price']).sum()).reset_index()
                    monthly_sales.columns = ['Month', 'Revenue']
                    
                    fig_month = px.area(monthly_sales, x='Month', y='Revenue',
                                       title='Monthly Revenue Trend',
                                       labels={'Revenue': 'Revenue (₹)'})
                    fig_month.update_traces(fillcolor='rgba(40, 167, 69, 0.3)', line_color='#28a745', line_width=2)
                    fig_month.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color="white",
                        height=300
                    )
                    st.plotly_chart(fig_month, use_container_width=True)
                    
                    # Top Products Performance
                    st.markdown(f"#### 🏆 {t('top_products')}")
                    product_sales = orders_with_products.groupby('product_name').agg({
                        'quantity': 'sum',
                        'final_price': lambda x: (orders_with_products.loc[x.index, 'quantity'] * x).sum()
                    }).reset_index().sort_values('final_price', ascending=False).head(5)
                    product_sales.columns = ['Product', 'Quantity Sold (kg)', 'Revenue (₹)']
                    
                    fig_top = px.bar(product_sales, x='Revenue (₹)', y='Product', 
                                    orientation='h',
                                    title='Top 5 Products by Revenue',
                                    color='Revenue (₹)',
                                    color_continuous_scale=['#1e7e34', '#28a745', '#5cb85c'])
                    fig_top.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color="white",
                        height=300,
                        showlegend=False
                    )
                    st.plotly_chart(fig_top, use_container_width=True)
                    
                    # Product Performance Pie Chart
                    st.markdown(f"#### 🥧 {t('product_sales_dist')}")
                    product_revenue = orders_with_products.groupby('product_name').apply(
                        lambda x: (x['quantity'] * x['final_price']).sum()
                    ).reset_index()
                    product_revenue.columns = ['Product', 'Revenue']
                    product_revenue = product_revenue.sort_values('Revenue', ascending=False).head(10)
                    
                    fig_prod_pie = px.pie(product_revenue, values='Revenue', names='Product',
                                         title='Top 10 Products Revenue Share',
                                         color_discrete_sequence=px.colors.sequential.Greens)
                    fig_prod_pie.update_traces(textposition='auto', textinfo='percent+label')
                    fig_prod_pie.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color="white",
                        height=450,
                        showlegend=False
                    )
                    st.plotly_chart(fig_prod_pie, use_container_width=True)
                    
                    # Buyer Analysis
                    st.markdown(f"#### 👥 {t('customer_analysis')}")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Revenue by Buyer
                        buyers_df = get_users_data('buyer')
                        buyer_revenue = my_orders.groupby('buyer_id').apply(
                            lambda x: (x['quantity'] * x['final_price']).sum()
                        ).reset_index()
                        buyer_revenue.columns = ['buyer_id', 'Revenue']
                        buyer_revenue = pd.merge(buyer_revenue, buyers_df[['id', 'name', 'location']], 
                                                left_on='buyer_id', right_on='id', how='left')
                        buyer_revenue = buyer_revenue.sort_values('Revenue', ascending=False).head(8)
                        
                        fig_buyer_pie = px.pie(buyer_revenue, values='Revenue', names='name',
                                              title='Revenue by Top Buyers',
                                              color_discrete_sequence=px.colors.sequential.Teal)
                        fig_buyer_pie.update_traces(textposition='inside', textinfo='percent')
                        fig_buyer_pie.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            font_color="white",
                            height=350
                        )
                        st.plotly_chart(fig_buyer_pie, use_container_width=True)
                    
                    with col2:
                        # Order Status Distribution
                        status_dist = my_orders['status'].value_counts().reset_index()
                        status_dist.columns = ['Status', 'Count']
                        
                        fig_status_pie = px.pie(status_dist, values='Count', names='Status',
                                               title='Order Status Distribution',
                                               color_discrete_sequence=['#28a745', '#ffc107', '#dc3545'])
                        fig_status_pie.update_traces(textposition='inside', textinfo='percent+label')
                        fig_status_pie.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            font_color="white",
                            height=350
                        )
                        st.plotly_chart(fig_status_pie, use_container_width=True)
                    
                    # Average Order Value & Quantity Distribution
                    st.markdown(f"#### 📊 {t('statistical_analysis')}")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown(f"#### 💰 {t('avg_order_value')}")
                        my_orders['order_value'] = my_orders['quantity'] * my_orders['final_price']
                        avg_order = my_orders['order_value'].mean()
                        max_order = my_orders['order_value'].max()
                        min_order = my_orders['order_value'].min()
                        
                        st.metric("Average Order Value", f"₹{avg_order:,.2f}")
                        col_a, col_b = st.columns(2)
                        col_a.metric("Max Order", f"₹{max_order:,.2f}")
                        col_b.metric("Min Order", f"₹{min_order:,.2f}")
                        
                        # Order value distribution
                        fig_dist = px.histogram(my_orders, x='order_value', 
                                               title='Order Value Distribution',
                                               labels={'order_value': 'Order Value (₹)'},
                                               nbins=15,
                                               color_discrete_sequence=['#28a745'])
                        fig_dist.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color="white",
                            height=250
                        )
                        st.plotly_chart(fig_dist, use_container_width=True)
                    
                    with col2:
                        st.markdown(f"#### 📦 {t('sales_volume')}")
                        total_qty = my_orders['quantity'].sum()
                        avg_qty = my_orders['quantity'].mean()
                        st.metric("Total Quantity Sold", f"{total_qty:,.0f} kg")
                        st.metric("Avg Quantity per Order", f"{avg_qty:,.1f} kg")
                        
                        # Quantity distribution
                        fig_qty = px.histogram(my_orders, x='quantity',
                                              title='Quantity Distribution',
                                              labels={'quantity': 'Quantity (kg)'},
                                              nbins=15,
                                              color_discrete_sequence=['#5cb85c'])
                        fig_qty.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color="white",
                            height=250
                        )
                        st.plotly_chart(fig_qty, use_container_width=True)
                    
                    # Time-based Analysis
                    st.markdown(f"#### ⏰ {t('time_performance')}")
                    my_orders['day_of_week'] = pd.to_datetime(my_orders['timestamp']).dt.day_name()
                    my_orders['hour'] = pd.to_datetime(my_orders['timestamp']).dt.hour
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Sales by Day of Week
                        day_sales = my_orders.groupby('day_of_week').apply(
                            lambda x: (x['quantity'] * x['final_price']).sum()
                        ).reset_index()
                        day_sales.columns = ['Day', 'Revenue']
                        
                        # Order days properly
                        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                        day_sales['Day'] = pd.Categorical(day_sales['Day'], categories=day_order, ordered=True)
                        day_sales = day_sales.sort_values('Day')
                        
                        fig_day = px.bar(day_sales, x='Day', y='Revenue',
                                        title='Sales by Day of Week',
                                        color='Revenue',
                                        color_continuous_scale=['#1e7e34', '#28a745', '#5cb85c'])
                        fig_day.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color="white",
                            height=300,
                            showlegend=False
                        )
                        st.plotly_chart(fig_day, use_container_width=True)
                    
                    with col2:
                        # Sales by Hour
                        hour_sales = my_orders.groupby('hour').size().reset_index(name='Orders')
                        
                        fig_hour = px.line(hour_sales, x='hour', y='Orders',
                                          title='Orders by Hour of Day',
                                          markers=True)
                        fig_hour.update_traces(line_color='#28a745', marker=dict(size=8))
                        fig_hour.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color="white",
                            height=300,
                            xaxis_title="Hour (24h format)",
                            yaxis_title="Number of Orders"
                        )
                        st.plotly_chart(fig_hour, use_container_width=True)
                else:
                    st.info("Complete orders to see performance data.")
            else:
                st.info("No sales data yet.")
        
        with tab2:
            col1, col2 = st.columns(2)
            with col1:
                st.metric("🌡️ Temperature", "24°C", "2°C")
                st.metric("☔ Rain Chance", "30%", "-10%")
            with col2:
                st.metric("💨 Humidity", "78%", "-5%")
                st.metric("🌪️ Wind", "12 km/h", "3 km/h")
        
        with tab3:
            st.success("**Today's Recommendations:**\n- Check moisture levels\n- Monitor for pests\n- Update product prices")
            st.info("**Market Trends:**\n- Onion prices rising\n- High demand for organic crops")
    
    else:  # Buyer dashboard
        st.title(f"🏪 {t('buyer')} {t('dashboard')}")
        
        orders_df = read_csv_robust(ORDERS_CSV, ORDER_COLS)
        my_orders = orders_df[orders_df['buyer_id'] == user_id] if not orders_df.empty else pd.DataFrame()
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f'<div class="kpi-card"><h3>{t("total_orders")}</h3><h2>{len(my_orders)}</h2></div>', unsafe_allow_html=True)
            
            chats = read_csv_robust(CHATS_CSV, CHAT_COLS)
            unique = len(chats[chats['buyer_id'] == user_id].drop_duplicates(subset=['product_id'])) if not chats.empty else 0
            st.markdown(f'<div class="kpi-card"><h3>{t("active_negotiations")}</h3><h2>{unique}</h2></div>', unsafe_allow_html=True)
        
        with col2:
            completed = len(my_orders[my_orders['status'] == 'Completed']) if not my_orders.empty else 0
            st.markdown(f'<div class="kpi-card"><h3>{t("completed")}</h3><h2>{completed}</h2></div>', unsafe_allow_html=True)
            
            total = 0
            if not my_orders.empty:
                total = (my_orders['quantity'] * my_orders['final_price']).sum()
            st.markdown(f'<div class="kpi-card"><h3>{t("total_spent")}</h3><h2>₹{total:,.0f}</h2></div>', unsafe_allow_html=True)
        
        st.markdown("### 📊 Market Insights")
        
        tab1, tab2, tab3 = st.tabs(["📈 Trends", "🔥 Hot Deals", "📍 Nearby"])
        
        with tab1:
            if not my_orders.empty and 'timestamp' in my_orders.columns:
                my_orders['date'] = pd.to_datetime(my_orders['timestamp']).dt.date
                my_orders['month'] = pd.to_datetime(my_orders['timestamp']).dt.to_period('M').astype(str)
                
                # Spending Trends
                st.markdown("#### 📈 Spending Trends")
                daily_spending = my_orders.groupby('date').apply(lambda x: (x['quantity'] * x['final_price']).sum()).reset_index()
                daily_spending.columns = ['Date', 'Spending']
                
                if len(daily_spending) > 0:
                    fig_spend = px.line(daily_spending, x='Date', y='Spending',
                                       title='Daily Spending Pattern',
                                       labels={'Spending': 'Amount Spent (₹)'})
                    fig_spend.update_traces(line_color='#0D6EFD', line_width=3)
                    fig_spend.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color="white",
                        height=300
                    )
                    st.plotly_chart(fig_spend, use_container_width=True)
                    
                    # Purchase by Category
                    st.markdown("#### 🛒 Purchases by Category")
                    products_df = get_products_data()
                    orders_with_products = pd.merge(my_orders, products_df[['id', 'category', 'product_name']], 
                                                   left_on='product_id', right_on='id', how='left')
                    
                    category_spending = orders_with_products.groupby('category').agg({
                        'quantity': 'sum',
                        'final_price': lambda x: (orders_with_products.loc[x.index, 'quantity'] * x).sum()
                    }).reset_index()
                    category_spending.columns = ['Category', 'Total Quantity (kg)', 'Amount Spent (₹)']
                    
                    fig_cat_pie = px.pie(category_spending, values='Amount Spent (₹)', names='Category',
                                        title='Spending Distribution by Category',
                                        color_discrete_sequence=px.colors.sequential.Blues_r)
                    fig_cat_pie.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color="white",
                        height=350
                    )
                    st.plotly_chart(fig_cat_pie, use_container_width=True)
                    
                    # Monthly Spending Analysis
                    st.markdown("#### 📊 Monthly Spending Analysis")
                    monthly_spending = my_orders.groupby('month').apply(lambda x: (x['quantity'] * x['final_price']).sum()).reset_index()
                    monthly_spending.columns = ['Month', 'Spending']
                    
                    fig_month_bar = px.bar(monthly_spending, x='Month', y='Spending',
                                          title='Monthly Spending',
                                          color='Spending',
                                          color_continuous_scale=['#0a58ca', '#0D6EFD', '#6ea8fe'])
                    fig_month_bar.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color="white",
                        height=300,
                        showlegend=False
                    )
                    st.plotly_chart(fig_month_bar, use_container_width=True)
                    
                    # Top Products Purchased
                    st.markdown("#### 🏆 Most Purchased Products")
                    product_purchases = orders_with_products.groupby('product_name').agg({
                        'quantity': 'sum',
                        'final_price': lambda x: (orders_with_products.loc[x.index, 'quantity'] * x).sum()
                    }).reset_index().sort_values('quantity', ascending=False).head(5)
                    product_purchases.columns = ['Product', 'Quantity (kg)', 'Amount Spent (₹)']
                    
                    fig_top_prod = px.bar(product_purchases, x='Quantity (kg)', y='Product',
                                         orientation='h',
                                         title='Top 5 Products by Quantity',
                                         color='Amount Spent (₹)',
                                         color_continuous_scale=['#0a58ca', '#0D6EFD', '#6ea8fe'])
                    fig_top_prod.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color="white",
                        height=300
                    )
                    st.plotly_chart(fig_top_prod, use_container_width=True)
                    
                    # Buying Patterns Analysis
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("#### 💰 Average Purchase Value")
                        my_orders['purchase_value'] = my_orders['quantity'] * my_orders['final_price']
                        avg_purchase = my_orders['purchase_value'].mean()
                        st.metric("Average Purchase", f"₹{avg_purchase:,.2f}")
                        
                        # Purchase frequency
                        st.markdown("#### 📅 Purchase Frequency")
                        purchase_count = len(my_orders)
                        if purchase_count > 1:
                            date_range = (my_orders['date'].max() - my_orders['date'].min()).days + 1
                            freq = purchase_count / max(date_range, 1)
                            st.metric("Purchases per Day", f"{freq:.2f}")
                        else:
                            st.info("More purchases needed for frequency analysis")
                    
                    with col2:
                        st.markdown("#### 📦 Total Volume Purchased")
                        total_qty = my_orders['quantity'].sum()
                        st.metric("Total Quantity", f"{total_qty:,.0f} kg")
                        
                        # Price sensitivity analysis
                        st.markdown("#### 💵 Average Price Paid")
                        avg_price = my_orders['final_price'].mean()
                        st.metric("Avg Price/kg", f"₹{avg_price:.2f}")
                    
                    # Farmer Diversity
                    st.markdown("#### 👨‍🌾 Farmer Network")
                    unique_farmers = my_orders['farmer_id'].nunique()
                    farmers_df = get_users_data('farmer')
                    
                    farmer_orders = my_orders.groupby('farmer_id').size().reset_index(name='order_count')
                    farmer_orders = pd.merge(farmer_orders, farmers_df[['id', 'name', 'location']], 
                                           left_on='farmer_id', right_on='id', how='left')
                    
                    fig_farmer = px.bar(farmer_orders.sort_values('order_count', ascending=False).head(10),
                                       x='order_count', y='name',
                                       orientation='h',
                                       title='Top Farmers by Order Count',
                                       labels={'order_count': 'Number of Orders', 'name': 'Farmer'})
                    fig_farmer.update_traces(marker_color='#0D6EFD')
                    fig_farmer.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color="white",
                        height=300
                    )
                    st.plotly_chart(fig_farmer, use_container_width=True)
                    
                    st.info(f"📊 You've purchased from **{unique_farmers}** different farmers")
                else:
                    st.info("Complete purchases to see detailed analysis.")
            else:
                # Show market trends when no purchase history
                st.markdown("#### 📈 Market Price Trends")
                trending_data = pd.DataFrame({
                    'Crop': ['Onion', 'Tomato', 'Potato', 'Rice'],
                    'Price': [28, 18, 16, 23],
                    'Change': ['+12%', '-10%', '+7%', '+5%']
                })
                
                for _, row in trending_data.iterrows():
                    color = "#28a745" if row['Change'].startswith('+') else "#dc3545"
                    st.markdown(f"""
                    <div style="display: flex; justify-content: space-between; align-items: center; padding: 0.5rem; margin: 0.2rem 0; background: rgba(22, 27, 34, 0.6); border-radius: 8px;">
                        <span style="font-weight: 600;">{row['Crop']}</span>
                        <div>
                            <span style="margin-right: 10px;">₹{row['Price']}/kg</span>
                            <span style="color: {color}; font-size: 0.9rem;">{row['Change']}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.info("💡 Start purchasing to see your personalized analytics!")
        
        with tab2:
            st.success("🔥 **Flash Sale:** Organic Onions - 20% off")
            st.info("💰 **Best Price:** Premium Rice at ₹22/kg")
            st.warning("⏰ **Limited Time:** Fresh Tomatoes - Buy 2 Get 1")
        
        with tab3:
            st.markdown("📍 **Farmers near you:**")
            st.write("• Ramesh Kumar - 2.5 km")
            st.write("• Suresh Patel - 4.1 km") 
            st.write("• Kavita Singh - 5.8 km")

# Innovative Feature 1: Smart Contracts for Farmers
def render_smart_contracts_page(user_id):
    st.title(f"📜 {t('smart_contracts')}")
    
    if st.session_state.user_type == 'buyer':
        st.markdown("### Create Smart Contract")
        
        products = get_products_data()[get_products_data()['status'] == 'Available']
        if not products.empty:
            farmers = get_users_data('farmer')
            products = pd.merge(products, farmers[['id', 'name']], left_on='farmer_id', right_on='id', suffixes=('', '_f'))
            
            product_options = {f"{row['product_name']} - {row['name']}": row['id'] for _, row in products.iterrows()}
            
            with st.form("create_contract"):
                selected_product = st.selectbox("Select Product", list(product_options.keys()))
                quantity = st.number_input("Quantity (kg)", min_value=1, value=10)
                price_per_kg = st.number_input("Price per kg (₹)", min_value=0.1, value=25.0, step=0.5)
                
                st.markdown("**Contract Terms:**")
                delivery_days = st.slider("Delivery within (days)", 1, 30, 7)
                quality_guarantee = st.checkbox("Quality Guarantee", value=True)
                payment_terms = st.selectbox("Payment Terms", ["Pay on Delivery", "50% Advance", "Full Advance"])
                
                total_amount = quantity * price_per_kg
                st.info(f"**Total Contract Value:** ₹{total_amount:,.2f}")
                
                if st.form_submit_button("🔒 Create Smart Contract", type="primary"):
                    if selected_product:
                        product_id = product_options[selected_product]
                        farmer_id = products[products['id'] == product_id].iloc[0]['farmer_id']
                        
                        terms = {
                            "quantity": quantity,
                            "price_per_kg": price_per_kg,
                            "total_amount": total_amount,
                            "delivery_days": delivery_days,
                            "quality_guarantee": quality_guarantee,
                            "payment_terms": payment_terms
                        }
                        
                        contract_id, blockchain_hash = create_smart_contract(user_id, farmer_id, product_id, json.dumps(terms))
                        
                        st.success(f"✅ Smart Contract Created!")
                        st.markdown(f"**Contract ID:** {contract_id}")
                        st.markdown(f"**Blockchain Hash:** `{blockchain_hash}`")
                        
                        # Auto-finalize the sale if terms are accepted
                        finalize_sale(product_id, user_id, farmer_id, quantity, price_per_kg, contract_id)
    
    # Show existing contracts
    st.markdown("---")
    st.markdown("### Your Smart Contracts")
    
    contracts_df = read_csv_robust(CONTRACTS_CSV, CONTRACT_COLS)
    user_contracts = contracts_df[
        (contracts_df['buyer_id'] == user_id) if st.session_state.user_type == 'buyer' 
        else (contracts_df['farmer_id'] == user_id)
    ]
    
    if not user_contracts.empty:
        for _, contract in user_contracts.iterrows():
            with st.expander(f"Contract #{contract['contract_id']} - {contract['status']}"):
                terms = json.loads(contract['terms'])
                
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Quantity:** {terms['quantity']} kg")
                    st.write(f"**Price:** ₹{terms['price_per_kg']}/kg")
                    st.write(f"**Total:** ₹{terms['total_amount']:,.2f}")
                
                with col2:
                    st.write(f"**Delivery:** {terms['delivery_days']} days")
                    st.write(f"**Payment:** {terms['payment_terms']}")
                    st.write(f"**Quality Guarantee:** {'✅' if terms['quality_guarantee'] else '❌'}")
                
                st.code(f"Blockchain: {contract['blockchain_hash']}", language="text")
    else:
        st.info("No smart contracts yet.")

# Innovative Feature 2: Virtual Warehouse for Farmers
def render_virtual_warehouse_page(farmer_id):
    st.title(f"🏪 {t('virtual_warehouse')}")
    st.markdown("*IoT-enabled storage monitoring and management*")
    
    # Add products to warehouse
    st.markdown("### Add to Virtual Warehouse")
    
    my_products = get_products_data()[get_products_data()['farmer_id'] == farmer_id]
    if not my_products.empty:
        with st.form("add_to_warehouse"):
            product_options = {row['product_name']: row['id'] for _, row in my_products.iterrows()}
            selected_product = st.selectbox("Select Product", list(product_options.keys()))
            quantity = st.number_input("Quantity to Store (kg)", min_value=1, value=10)
            
            if st.form_submit_button("📦 Add to Warehouse", type="primary"):
                if selected_product:
                    product_id = product_options[selected_product]
                    warehouse_id = add_to_virtual_warehouse(farmer_id, product_id, quantity)
                    st.success(f"✅ Added to Warehouse! ID: {warehouse_id}")
    
    # Show warehouse inventory
    st.markdown("---")
    st.markdown("### Warehouse Inventory")
    
    warehouse_df = read_csv_robust(WAREHOUSE_CSV, WAREHOUSE_COLS)
    my_inventory = warehouse_df[warehouse_df['farmer_id'] == farmer_id]
    
    if not my_inventory.empty:
        products_df = get_products_data()
        
        for _, item in my_inventory.iterrows():
            product = products_df[products_df['id'] == item['product_id']]
            if not product.empty:
                product_name = product.iloc[0]['product_name']
                
                with st.container():
                    col1, col2, col3 = st.columns([2, 1, 1])
                    
                    with col1:
                        quality_color = QUALITY_SCORES[item['quality_score']]['color']
                        st.markdown(f"**{product_name}**")
                        st.markdown(f"<span style='color: {quality_color}'>● {item['quality_score']} Quality</span>", unsafe_allow_html=True)
                        st.caption(f"Stored: {item['storage_date']}")
                    
                    with col2:
                        st.metric("Quantity", f"{item['quantity']} kg")
                        st.metric("Temp", f"{item['temperature']:.1f}°C")
                    
                    with col3:
                        st.metric("Humidity", f"{item['humidity']:.1f}%")
                        
                        # Quality-based pricing suggestion
                        base_price = product.iloc[0]['price']
                        suggested_price = base_price * QUALITY_SCORES[item['quality_score']]['premium']
                        st.metric("Suggested Price", f"₹{suggested_price:.2f}/kg")
                
                st.markdown("---")
    else:
        st.info("No items in warehouse yet.")

# Innovative Feature 3: AI-Powered Quality Scanner for Buyers
def render_quality_scanner_page():
    st.title(f"🔍 {t('quality_scanner')}")
    st.markdown("*AI-powered crop quality assessment*")
    
    # Simulate quality scanning
    st.markdown("### Scan Product Quality")
    
    uploaded_image = st.file_uploader("Upload Product Image", type=['png', 'jpg', 'jpeg'])
    
    if uploaded_image:
        col1, col2 = st.columns(2)
        
        with col1:
            st.image(uploaded_image, caption="Uploaded Image", use_container_width=True)
        
        with col2:
            if st.button("🔍 Analyze Quality", type="primary", use_container_width=True):
                # Simulate AI analysis
                with st.spinner("Analyzing image..."):
                    time.sleep(2)
                
                # Simulated results
                quality_score = random.choice(["Excellent", "Good", "Average", "Below Average"])
                confidence = random.uniform(85, 98)
                
                quality_data = QUALITY_SCORES[quality_score]
                
                st.markdown(f"""
                <div style="padding: 1rem; background: {quality_data['color']}20; border-radius: 10px; border-left: 4px solid {quality_data['color']};">
                    <h3 style="color: {quality_data['color']}; margin: 0;">Quality: {quality_score}</h3>
                    <p style="margin: 0.5rem 0;">Confidence: {confidence:.1f}%</p>
                    <p style="margin: 0;">Score: {quality_data['score']}/100</p>
                </div>
                """, unsafe_allow_html=True)
                
                # AI Analysis Details
                st.markdown("#### 🤖 AI Analysis Report")
                
                analysis_details = {
                    "Color Consistency": random.uniform(80, 95),
                    "Size Uniformity": random.uniform(75, 90),
                    "Surface Quality": random.uniform(85, 98),
                    "Freshness Index": random.uniform(70, 95),
                    "Defect Detection": random.uniform(5, 25)
                }
                
                for metric, score in analysis_details.items():
                    if metric == "Defect Detection":
                        # Lower is better for defects
                        color = "#28a745" if score < 15 else "#ffc107" if score < 25 else "#dc3545"
                        st.progress(1 - score/100, text=f"{metric}: {score:.1f}% defects detected")
                    else:
                        color = "#28a745" if score > 85 else "#ffc107" if score > 75 else "#dc3545"
                        st.progress(score/100, text=f"{metric}: {score:.1f}%")
                
                # Price recommendation
                base_price = 25.0  # Example base price
                recommended_price = base_price * quality_data['premium']
                
                st.success(f"💰 **Recommended Price Range:** ₹{recommended_price-2:.2f} - ₹{recommended_price+3:.2f} per kg")
                
                # Quality tips
                if quality_score in ["Below Average", "Average"]:
                    st.warning("💡 **Quality Improvement Tips:**")
                    st.write("- Check for better storage conditions")
                    st.write("- Verify harvest timing")
                    st.write("- Consider post-harvest treatment")

# Enhanced Price Predictor Feature
def render_price_predictor_page():
    st.title(f"📊 {t('price_predictor')}")
    st.markdown("*AI-powered market price forecasting*")
    
    # Crop selection
    crop_options = list(PRICE_PREDICTIONS.keys())
    selected_crop = st.selectbox("Select Crop", crop_options)
    
    if selected_crop:
        prediction = PRICE_PREDICTIONS[selected_crop]
        
        # Current price card
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown(f'<div class="kpi-card"><h3>Current Price</h3><h2>₹{prediction["current"]}/kg</h2></div>', unsafe_allow_html=True)
        
        with col2:
            change = prediction["next_week"] - prediction["current"]
            change_pct = (change / prediction["current"]) * 100
            change_color = "#28a745" if change > 0 else "#dc3545" if change < 0 else "#6c757d"
            st.markdown(f'<div class="kpi-card"><h3>Next Week</h3><h2 style="color: {change_color};">₹{prediction["next_week"]}/kg</h2><p style="color: {change_color}; margin:0;">{change_pct:+.1f}%</p></div>', unsafe_allow_html=True)
        
        with col3:
            month_change = prediction["next_month"] - prediction["current"]
            month_change_pct = (month_change / prediction["current"]) * 100
            month_color = "#28a745" if month_change > 0 else "#dc3545" if month_change < 0 else "#6c757d"
            st.markdown(f'<div class="kpi-card"><h3>Next Month</h3><h2 style="color: {month_color};">₹{prediction["next_month"]}/kg</h2><p style="color: {month_color}; margin:0;">{month_change_pct:+.1f}%</p></div>', unsafe_allow_html=True)
        
        # Price trend chart
        st.markdown("### 📈 Price Forecast Chart")
        
        dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now() + timedelta(days=30), freq='D')
        
        # Generate historical and predicted prices
        historical_prices = []
        for i in range(30):
            base = prediction["current"]
            variation = random.uniform(-3, 3)
            historical_prices.append(max(1, base + variation))
        
        future_prices = []
        for i in range(31):
            if i <= 7:
                price = prediction["current"] + (prediction["next_week"] - prediction["current"]) * (i / 7)
            else:
                week_price = prediction["next_week"]
                month_price = prediction["next_month"]
                progress = (i - 7) / 23  # 30 - 7 days remaining
                price = week_price + (month_price - week_price) * progress
            
            variation = random.uniform(-1, 1)
            future_prices.append(max(1, price + variation))
        
        all_prices = historical_prices + future_prices
        
        chart_data = pd.DataFrame({
            'Date': dates,
            'Price': all_prices,
            'Type': ['Historical'] * 30 + ['Predicted'] * 31
        })
        
        fig = px.line(chart_data, x='Date', y='Price', color='Type', 
                     title=f'{selected_crop} Price Forecast',
                     labels={'Price': 'Price (₹/kg)'})
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color="white",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Market factors
        st.markdown("### 🎯 Market Factors")
        
        factors = [
            {"factor": "Weather Conditions", "impact": "High", "description": "Monsoon predictions affect crop yield"},
            {"factor": "Export Demand", "impact": "Medium", "description": "International market showing increased interest"},
            {"factor": "Storage Capacity", "impact": "Low", "description": "Adequate warehouse facilities available"},
            {"factor": "Transportation", "impact": "Medium", "description": "Fuel price fluctuations impact logistics"}
        ]
        
        for factor in factors:
            impact_color = {"High": "#dc3545", "Medium": "#ffc107", "Low": "#28a745"}[factor["impact"]]
            st.markdown(f"""
            <div style="padding: 0.8rem; margin: 0.5rem 0; background: rgba(22, 27, 34, 0.6); border-radius: 8px; border-left: 4px solid {impact_color};">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <strong>{factor["factor"]}</strong>
                    <span style="color: {impact_color}; font-size: 0.9rem; font-weight: 600;">{factor["impact"]} Impact</span>
                </div>
                <p style="margin: 0.3rem 0 0 0; color: #8b949e; font-size: 0.9rem;">{factor["description"]}</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Recommendations
        trend = prediction["trend"]
        if trend == "up":
            st.success("📈 **Recommendation:** Prices are trending upward. Good time to sell for farmers, consider buying soon for buyers.")
        elif trend == "down":
            st.error("📉 **Recommendation:** Prices are declining. Farmers should consider holding inventory, buyers can wait for better prices.")
        else:
            st.info("📊 **Recommendation:** Prices are stable. Good time for steady transactions.")

# Enhanced Marketplace with Buy Now Fix
def render_marketplace_page(buyer_id):
    st.title(f"🏪 {t('marketplace')}")

    # Ensure clean state for buy-now flow when entering marketplace
    if 'buy_now_product' not in st.session_state:
        st.session_state.buy_now_product = None
    
    if 'chat_view' in st.session_state and st.session_state.chat_view:
        if st.button("⬅️ Back"):
            st.session_state.chat_view = None
            st.rerun()
        render_negotiation_chat_page(st.session_state.chat_view['product_id'], st.session_state.chat_view['buyer_id'])
    else:
        products = get_products_data()
        available_products = products[products['status'] == 'Available'].copy()
        
        if not available_products.empty:
            farmers = get_users_data('farmer')
            # Use 'how="left"' to prevent products from disappearing if farmer_id is bad
            available_products = pd.merge(
                available_products, 
                farmers[['id', 'name', 'location']], 
                left_on='farmer_id', 
                right_on='id', 
                suffixes=('', '_f'),
                how='left' 
            )
        
        # Mobile-optimized filters
        with st.expander("🔍 Filters", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                search = st.text_input(f"🔍 {t('search')}", placeholder=f"{t('search')} products...")
                if not available_products.empty:
                    unique_categories = available_products['category'].unique()
                    cats = ['All'] + sorted([cat for cat in unique_categories if pd.notna(cat)])
                    cat = st.selectbox(t('category'), cats)
                else:
                    cat = 'All'
            with col2:
                sort = st.selectbox(t('sort'), ["Name", "Price: Low to High", "Price: High to Low", "Quality: High to Low"])
                
                if not available_products.empty and available_products['price'].notna().any():
                    price_min = float(available_products['price'].min())
                    price_max = float(available_products['price'].max())
                    
                    if price_min < price_max:
                        min_price, max_price = st.slider("Price Range (₹/kg)", price_min, price_max, (price_min, price_max))
                    else:
                        min_price = max_price = price_min
                        st.info(f"All products are priced at ₹{price_min:.2f}/kg")

        # Apply filters
        filtered_products = available_products.copy()
        
        if not filtered_products.empty:
            if search:
                filtered_products = filtered_products[filtered_products['product_name'].str.contains(search, case=False, na=False)]
            if 'cat' in locals() and cat != 'All':
                filtered_products = filtered_products[filtered_products['category'] == cat]
            if 'min_price' in locals():
                filtered_products = filtered_products[(filtered_products['price'] >= min_price) & (filtered_products['price'] <= max_price)]
            
            if sort == "Price: Low to High":
                filtered_products = filtered_products.sort_values('price')
            elif sort == "Price: High to Low":
                filtered_products = filtered_products.sort_values('price', ascending=False)
            elif sort == "Quality: High to Low":
                quality_order = {"Excellent": 4, "Good": 3, "Average": 2, "Below Average": 1}
                if 'quality_score' in filtered_products.columns:
                    filtered_products['quality_rank'] = filtered_products['quality_score'].map(quality_order).fillna(2)
                    filtered_products = filtered_products.sort_values('quality_rank', ascending=False)
            else:
                filtered_products = filtered_products.sort_values('product_name')
        
        st.markdown("---")
        
        if filtered_products.empty:
            st.info(t('no_products'))
            return
        
        st.markdown(f"### Found {len(filtered_products)} Products")
        
        for i, (_, row) in enumerate(filtered_products.iterrows()):
            with st.container():
                col1, col2 = st.columns([1, 2])
                with col1:
                    if 'image_path' in row and pd.notna(row['image_path']) and os.path.exists(row['image_path']):
                        st.image(row['image_path'], use_container_width=True)
                    else:
                        st.image('https://placehold.co/300x200/222/FFF?text=No+Image', use_container_width=True)
                with col2:
                    st.markdown(f"### {row['product_name']}")
                    st.caption(f"🌾 {row.get('category', 'N/A')}")
                    st.caption(f"👨‍🌾 {row.get('name', 'N/A')}")
                    st.caption(f"📍 {row.get('location', 'N/A')}")
                    if 'quality_score' in row and pd.notna(row['quality_score']):
                        quality_color = QUALITY_SCORES.get(row['quality_score'], QUALITY_SCORES['Average'])['color']
                        st.markdown(f"<span style='background: {quality_color}20; color: {quality_color}; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem;'>🏆 {row['quality_score']} Quality</span>", unsafe_allow_html=True)
                    col_a, col_b = st.columns(2)
                    col_a.metric(t('price'), f"₹{row['price']:.2f}/kg")
                    col_b.metric(t('stock'), f"{row['quantity']} kg")
                    col_x, col_y = st.columns(2)
                    with col_x:
                        if st.button(f"🛒 {t('buy_now')}", key=f"buy_{row['id']}", use_container_width=True, type="primary"):
                            st.session_state.buy_now_product = row['id']
                            st.rerun()
                    with col_y:
                        if st.button(f"💬 {t('negotiate')}", key=f"neg_{row['id']}", use_container_width=True):
                            st.session_state.chat_view = {'product_id': row['id'], 'buyer_id': buyer_id}
                            st.rerun()
                st.markdown("---")
        
        # FIXED: Buy Now Modal - Now robust and reliable
        if 'buy_now_product' in st.session_state and st.session_state.buy_now_product:
            try:
                product_id = int(st.session_state.buy_now_product)
            except Exception:
                del st.session_state.buy_now_product
                st.error("Unable to open Buy Now. Please try again.")
                st.rerun()

            all_products = get_products_data().copy()
            farmers = get_users_data('farmer').copy()

            # Ensure numeric dtypes to avoid mismatches
            if 'id' in all_products.columns:
                all_products['id'] = pd.to_numeric(all_products['id'], errors='coerce')
            if 'farmer_id' in all_products.columns:
                all_products['farmer_id'] = pd.to_numeric(all_products['farmer_id'], errors='coerce')
            if 'id' in farmers.columns:
                farmers['id'] = pd.to_numeric(farmers['id'], errors='coerce')

            all_products_with_farmers = pd.merge(
                all_products,
                farmers[['id', 'name', 'location']],
                left_on='farmer_id',
                right_on='id',
                suffixes=('', '_f'),
                how='left'
            )

            product = all_products_with_farmers[all_products_with_farmers['id'] == product_id]

            if product.empty:
                del st.session_state.buy_now_product
                st.error("Product not found or unavailable.")
                st.rerun()
            
            p = product.iloc[0]

            st.markdown("---")
            st.markdown(f"## 🛒 {t('buy_now')}")

            with st.container():
                col1, col2 = st.columns([1, 2])
                with col1:
                    if 'image_path' in p and pd.notna(p['image_path']) and os.path.exists(p['image_path']):
                        st.image(p['image_path'])
                    else:
                        st.image('https://placehold.co/300x200/222/FFF?text=No+Image')
                with col2:
                    st.subheader(p['product_name'])
                    st.caption(f"Sold by: **{p.get('name', 'N/A')}**")
                    st.metric(f"{t('price')}/kg", f"₹{float(p['price']):.2f}")
                    st.metric(f"{t('stock')}", f"{float(p['quantity'])} kg")

                    with st.form("buy_now_form"):
                        max_qty = max(1.0, float(p['quantity']))
                        default_qty = min(10.0, max_qty)
                        
                        qty = st.number_input(
                            f"{t('quantity')} (kg)",
                            min_value=1.0,
                            max_value=float(max_qty),
                            step=1.0,
                            value=float(default_qty)
                        )
                        total_cost = qty * float(p['price'])
                        st.info(f"**Total Cost:** ₹{total_cost:,.2f}")

                        col_x, col_y = st.columns(2)
                        with col_x:
                            confirm = st.form_submit_button(f"✅ {t('confirm_purchase')}", use_container_width=True, type="primary")
                        with col_y:
                            cancel = st.form_submit_button("❌ Cancel", use_container_width=True)

                        if confirm:
                            # Check for missing farmer_id BEFORE calling finalize_sale
                            farmer_id_val = p.get('farmer_id')
                            if pd.isna(farmer_id_val):
                                st.error("Purchase failed: Farmer account is not valid or missing. Please contact support.")
                            else:
                                # Call finalize_sale. It will now handle success/error messages and reruns.
                                finalize_sale(product_id, buyer_id, int(farmer_id_val), qty, float(p['price']))

                        if cancel:
                            del st.session_state.buy_now_product
                            st.rerun()
# Enhanced Negotiation Chat (Mobile Optimized)
def render_negotiation_chat_page(product_id, buyer_id):
    """Mobile-optimized chat interface"""
    products_df = get_products_data()
    product = products_df[products_df['id'] == product_id]
    
    if product.empty:
        st.error("Product not found.")
        return
    
    p = product.iloc[0]
    farmer_id = p['farmer_id']
    
    farmers_df = get_users_data('farmer')
    buyers_df = get_users_data('buyer')
    
    # Safely get names with error handling
    farmer_result = farmers_df[farmers_df['id'] == farmer_id]
    if farmer_result.empty:
        st.error("Farmer not found.")
        return
    farmer_name = farmer_result.iloc[0]['name']
    
    buyer_result = buyers_df[buyers_df['id'] == buyer_id]
    if buyer_result.empty:
        st.error(f"Buyer not found. (ID: {buyer_id})")
        return
    buyer_name = buyer_result.iloc[0]['name']
    
    other_party_name = farmer_name if st.session_state.user_type == 'buyer' else buyer_name
    
    # Mobile-friendly header
    st.markdown(f"### 💬 Chat with {other_party_name}")
    st.caption(f"**{p['product_name']}** | ₹{p['price']:.2f}/kg | {p['quantity']} kg available")
    
    if st.button("🔄 Refresh", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    
    st.markdown("---")
    
    # Get chat history
    chats_df = read_csv_robust(CHATS_CSV, CHAT_COLS)
    current_chat = chats_df[
        (chats_df['product_id'] == product_id) & 
        (chats_df['buyer_id'] == buyer_id)
    ].sort_values('chat_id')
    
    # Determine current negotiation state
    last_state = current_chat.tail(1).iloc[0] if not current_chat.empty else None
    neg_status = last_state['negotiation_status'] if last_state is not None else 'new'
    
    # Mobile-optimized chat display
    with st.container():
        st.markdown("#### 💬 Conversation")
        
        if current_chat.empty:
            st.info("👋 Start the conversation by sending a message or making an offer!")
        else:
            # Display messages in mobile-friendly format
            for _, msg in current_chat.iterrows():
                timestamp = msg.get('timestamp', 'Just now')
                is_user_message = msg['sender_type'] == st.session_state.user_type
                
                if msg['sender_type'] == 'system':
                    st.success(f"✅ {msg['message']}")
                elif msg['is_offer']:
                    if is_user_message:
                        st.markdown(f"""
                        <div style="text-align: right; margin: 0.5rem 0;">
                            <div style="background: #0D6EFD; color: white; padding: 0.5rem 1rem; border-radius: 15px 15px 5px 15px; display: inline-block; max-width: 80%;">
                                💰 <strong>My Offer:</strong> ₹{msg['offer_price']:.2f}/kg
                            </div>
                            <div style="font-size: 0.8rem; color: #8b949e; margin-top: 0.2rem;">{timestamp}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div style="text-align: left; margin: 0.5rem 0;">
                            <div style="background: #28a745; color: white; padding: 0.5rem 1rem; border-radius: 15px 15px 15px 5px; display: inline-block; max-width: 80%;">
                                💰 <strong>Offer:</strong> ₹{msg['offer_price']:.2f}/kg
                            </div>
                            <div style="font-size: 0.8rem; color: #8b949e; margin-top: 0.2rem;">{timestamp}</div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    if is_user_message:
                        st.markdown(f"""
                        <div style="text-align: right; margin: 0.5rem 0;">
                            <div style="background: #0D6EFD; color: white; padding: 0.5rem 1rem; border-radius: 15px 15px 5px 15px; display: inline-block; max-width: 80%;">
                                {msg['message']}
                            </div>
                            <div style="font-size: 0.8rem; color: #8b949e; margin-top: 0.2rem;">{timestamp}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div style="text-align: left; margin: 0.5rem 0;">
                            <div style="background: rgba(22, 27, 34, 0.8); color: white; padding: 0.5rem 1rem; border-radius: 15px 15px 15px 5px; display: inline-block; max-width: 80%;">
                                {msg['message']}
                            </div>
                            <div style="font-size: 0.8rem; color: #8b949e; margin-top: 0.2rem;">{timestamp}</div>
                        </div>
                        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Negotiation state handling (same logic as before but mobile-optimized)
    if neg_status == 'deal_finalized':
        st.success(f"🎉 **Deal Finalized!** View in '{t('my_orders')}'")
    
    elif neg_status == 'quantity_approved':
        if st.session_state.user_type == 'farmer':
            st.info("⏳ Finalizing sale...")
            finalize_sale(product_id, buyer_id, farmer_id, last_state['requested_quantity'], last_state['offer_price'])
            add_chat_message(product_id, buyer_id, farmer_id, 'system', f'✅ Sale completed! {last_state["requested_quantity"]} kg at ₹{last_state["offer_price"]:.2f}/kg', negotiation_status='deal_finalized')
            time.sleep(1)
            st.rerun()
        else:
            st.success(f"✅ Farmer approved {last_state['requested_quantity']} kg at ₹{last_state['offer_price']:.2f}/kg")
    
    elif neg_status == 'quantity_requested':
        if st.session_state.user_type == 'farmer':
            st.warning(f"🛒 Buyer wants **{last_state['requested_quantity']} kg** at **₹{last_state['offer_price']:.2f}/kg**")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Approve", use_container_width=True, type="primary"):
                    add_chat_message(product_id, buyer_id, farmer_id, 'system', f'Farmer approved {last_state["requested_quantity"]} kg', negotiation_status='quantity_approved', offer_price=last_state['offer_price'], requested_quantity=last_state['requested_quantity'])
                    st.rerun()
            with col2:
                if st.button("❌ Decline", use_container_width=True):
                    add_chat_message(product_id, buyer_id, farmer_id, 'system', 'Farmer declined. Please renegotiate.', negotiation_status='ongoing')
                    st.rerun()
        else:
            st.info("⏳ Waiting for farmer approval...")
    
    elif neg_status == 'price_accepted':
        if st.session_state.user_type == 'buyer':
            st.success(f"✅ Price agreed: **₹{last_state['offer_price']:.2f}/kg**")
            with st.form("qty_form"):
                st.markdown("#### 📦 Confirm Quantity")
                qty = st.number_input("Quantity (kg)", min_value=1.0, max_value=float(p['quantity']), step=1.0, value=min(10.0, float(p['quantity'])))
                total = qty * last_state['offer_price']
                st.info(f"💰 Total: **₹{total:,.2f}**")
                if st.form_submit_button(f"🛒 {t('confirm_purchase')}", use_container_width=True, type="primary"):
                    add_chat_message(product_id, buyer_id, farmer_id, 'system', f'Buyer confirmed purchase of {qty} kg at ₹{last_state["offer_price"]:.2f}/kg (Total: ₹{total:,.2f})', negotiation_status='quantity_requested', offer_price=last_state['offer_price'], requested_quantity=qty)
                    st.rerun()
        else:
            st.info(f"✅ Approved ₹{last_state['offer_price']:.2f}/kg. Waiting for quantity confirmation...")
    
    else:
        # Handle ongoing negotiations
        offers = current_chat[current_chat['is_offer'] == True]
        last_offer = offers.tail(1) if not offers.empty else pd.DataFrame()
        
        if not last_offer.empty:
            offer = last_offer.iloc[0]
            if offer['sender_type'] != st.session_state.user_type:
                st.info(f"💰 **Pending Offer:** ₹{offer['offer_price']:.2f}/kg")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅ Accept", use_container_width=True, type="primary"):
                        add_chat_message(product_id, buyer_id, farmer_id, 'system', f'{st.session_state.user_type.title()} accepted ₹{offer["offer_price"]:.2f}/kg', negotiation_status='price_accepted', offer_price=offer['offer_price'])
                        st.rerun()
                with col2:
                    if st.button("🔄 Counter", use_container_width=True):
                        st.session_state.show_offer_form = True
                        st.rerun()
        
        # Make offer form
        if st.session_state.get('show_offer_form', True):
            st.markdown("#### 💰 Make Offer")
            with st.form("offer_form"):
                col1, col2 = st.columns([3, 1])
                with col1:
                    new_price = st.number_input("Price/kg (₹)", min_value=0.01, value=float(p['price']), step=0.50, format="%.2f")
                with col2:
                    send_offer = st.form_submit_button("📤 Send", use_container_width=True, type="primary")
                
                if send_offer:
                    add_chat_message(product_id, buyer_id, farmer_id, st.session_state.user_type, f'Offered ₹{new_price:.2f}/kg', is_offer=True, offer_price=new_price, negotiation_status='price_offered')
                    st.session_state.show_offer_form = False
                    st.rerun()
        
        # Send message form
        st.markdown("#### 💬 Send Message")
        with st.form("chat_form"):
            message = st.text_area("Type message", height=80, placeholder="Ask questions...")
            if st.form_submit_button("Send", use_container_width=True):
                if message.strip():
                    add_chat_message(product_id, buyer_id, farmer_id, st.session_state.user_type, message, negotiation_status='ongoing')
                    st.rerun()

# Enhanced AI Crop Advisor (same functionality, mobile-optimized layout)
def render_ai_crop_advisor_page():
    st.title(f"🤖 {t('ai_crop_advisor')}")
    st.markdown("*Get personalized recommendations based on your location and soil*")
    
    with st.container():
        st.markdown("### 📍 Farm Details")
        
        col1, col2 = st.columns(2)
        with col1:
            state = st.selectbox("State", ["Maharashtra", "Punjab", "Karnataka", "Uttar Pradesh", "Gujarat"])
            soil_type = st.selectbox("Soil Type", ["Black Soil", "Red Soil", "Alluvial Soil", "Clay Soil", "Sandy Soil"])
        
        with col2:
            land_area = st.number_input("Land Area (acres)", min_value=0.5, max_value=100.0, value=1.0, step=0.5)
            season = st.selectbox("Season", ["Kharif", "Rabi", "Zaid"])
        
        if st.button("🌾 Get AI Recommendations", type="primary", use_container_width=True):
            # Enhanced AI logic based on multiple factors
            recommendations = []
            
            if state == "Maharashtra":
                if soil_type in ["Black Soil", "Clay Soil"]:
                    recommendations = ["Cotton", "Sugarcane", "Soybean", "Onion"]
                else:
                    recommendations = ["Millets", "Onion", "Tomato"]
            elif state == "Punjab":
                recommendations = ["Wheat", "Rice", "Maize", "Sugarcane"]
            elif state == "Karnataka":
                recommendations = ["Cotton", "Ragi", "Sugarcane", "Coffee"]
            else:
                recommendations = ["Wheat", "Cotton", "Sugarcane", "Rice"]
            
            # Season-based filtering
            if season == "Kharif":
                recommendations = [crop for crop in recommendations if crop in ["Cotton", "Rice", "Sugarcane", "Soybean", "Maize"]]
            elif season == "Rabi":
                recommendations = [crop for crop in recommendations if crop in ["Wheat", "Onion", "Tomato", "Mustard"]]
            
            st.session_state.suggested_crops = recommendations[:4]  # Top 4 recommendations
            st.success("✅ AI Analysis Complete!")
    
    if 'suggested_crops' in st.session_state:
        st.markdown("---")
        st.markdown("### 🌱 AI Recommendations")
        
        # Mobile-optimized crop recommendations
        for i in range(0, len(st.session_state.suggested_crops), 2):
            col1, col2 = st.columns(2)
            
            for j, col in enumerate([col1, col2]):
                if i + j < len(st.session_state.suggested_crops):
                    crop = st.session_state.suggested_crops[i + j]
                    
                    # Get market data for the crop
                    market_data = PRICE_PREDICTIONS.get(crop, {"current": 25, "trend": "stable"})
                    trend_color = {"up": "#28a745", "down": "#dc3545", "stable": "#ffc107"}[market_data["trend"]]
                    trend_icon = {"up": "📈", "down": "📉", "stable": "📊"}[market_data["trend"]]
                    
                    with col:
                        st.markdown(f"""
                        <div style="padding: 1rem; background: rgba(40, 167, 69, 0.1); border-radius: 10px; border: 1px solid rgba(40, 167, 69, 0.3); text-align: center; margin-bottom: 1rem;">
                            <h3 style="color: #28a745; margin: 0.5rem 0;">{crop}</h3>
                            <p style="color: #8b949e; margin: 0; font-size: 0.9rem;">Current Price: ₹{market_data["current"]}/kg</p>
                            <p style="color: {trend_color}; margin: 0.2rem 0; font-size: 0.8rem;">{trend_icon} {market_data["trend"].title()} Trend</p>
                        </div>
                        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Fertilization schedule
        st.markdown("### 📅 Fertilization Schedule")
        
        selected_crop = st.selectbox("Select crop for detailed plan:", st.session_state.suggested_crops)
        
        if selected_crop and selected_crop in FERTILIZER_SCHEDULES:
            st.markdown(f"#### 🌾 Plan for **{selected_crop}** ({land_area} acres)")
            
            schedule = FERTILIZER_SCHEDULES[selected_crop]
            
            for i, item in enumerate(schedule):
                total_qty = item['quantity_per_acre'] * land_area
                
                st.markdown(f"""
                <div style="padding: 0.8rem; margin: 0.5rem 0; background: rgba(22, 27, 34, 0.6); border-radius: 8px; border-left: 4px solid #28a745;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong>Day {item['day']}</strong>
                            <p style="margin: 0.2rem 0 0 0; color: #8b949e; font-size: 0.9rem;">{item['fertilizer']}</p>
                        </div>
                        <div style="text-align: right;">
                            <div style="color: #28a745; font-weight: 600;">{total_qty:.1f} {item['unit']}</div>
                            <div style="font-size: 0.8rem; color: #8b949e;">({item['quantity_per_acre']} {item['unit']}/acre)</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            # Cost estimation
            est_cost = len(schedule) * 2000 * land_area
            st.info(f"💰 **Estimated Fertilizer Cost:** ₹{est_cost:,.0f}")
            
            # Download option
            schedule_data = []
            for item in schedule:
                total_qty = item['quantity_per_acre'] * land_area
                schedule_data.append({
                    "Timeline": item['day'],
                    "Fertilizer": item['fertilizer'],
                    "Qty per Acre": f"{item['quantity_per_acre']} {item['unit']}",
                    "Total Required": f"{total_qty:.1f} {item['unit']}"
                })
            
            schedule_df = pd.DataFrame(schedule_data)
            csv = schedule_df.to_csv(index=False)
            st.download_button("📥 Download Plan", data=csv, file_name=f"{selected_crop}_fertilization_plan.csv", mime="text/csv", use_container_width=True)
        
        elif selected_crop:
            st.info("Detailed schedule coming soon for this crop.")
        
        # Growing tips
        with st.expander("💡 Growing Tips"):
            st.markdown(f"""
            ### Tips for {selected_crop if 'selected_crop' in locals() else 'Selected Crop'}:
            
            🌱 **Preparation:**
            - Proper soil preparation and leveling
            - Use certified seeds from authorized dealers
            
            💧 **Irrigation:**
            - Follow recommended watering schedules
            - Monitor soil moisture regularly
            
            🐛 **Pest Management:**
            - Regular field monitoring
            - Integrated pest management approach
            
            🌾 **Harvesting:**
            - Harvest at optimal maturity
            - Proper post-harvest handling
            
            **Note:** Always consult local agricultural experts and extension services for region-specific advice.
            """)

# Other render functions (my_orders, my_chats, etc.) - mobile optimized versions
def render_my_orders_page(user_id, user_type):
    st.title(f"📋 {t('my_orders')}")
    
    orders = read_csv_robust(ORDERS_CSV, ORDER_COLS)
    my_orders = orders[orders[f'{user_type}_id'] == user_id]
    
    if my_orders.empty:
        st.info(t('no_orders'))
        return
    
    st.markdown(f"### {len(my_orders)} {t('total_orders')}")
    
    # Mobile-optimized order display
    if 'timestamp' in my_orders.columns:
        my_orders = my_orders.sort_values('timestamp', ascending=False)
    
    for _, order in my_orders.iterrows():
        prod_info = get_products_data()
        prod = prod_info[prod_info['id'] == order['product_id']]
        
        if prod.empty:
            continue
        
        p = prod.iloc[0]
        
        # Get other party info
        if user_type == 'farmer':
            other_df = get_users_data('buyer')
            other_id = order['buyer_id']
            label = t('buyer')
        else:
            other_df = get_users_data('farmer')
            other_id = order['farmer_id']
            label = t('farmer')
        
        other = other_df[other_df['id'] == other_id]
        other_name = other.iloc[0]['name'] if not other.empty else "Unknown"
        
        with st.container():
            # Mobile-friendly order card
            col1, col2 = st.columns([1, 3])
            
            with col1:
                if os.path.exists(p['image_path']):
                    st.image(p['image_path'], use_container_width=True)
                else:
                    st.image('https://placehold.co/200x150/222/FFF?text=No+Image', use_container_width=True)
            
            with col2:
                st.markdown(f"### {p['product_name']}")
                st.caption(f"Order #{order['order_id']}")
                st.caption(f"{label}: **{other_name}**")
                
                # Order details in mobile format
                col_a, col_b = st.columns(2)
                col_a.metric(t('quantity'), f"{order['quantity']} kg")
                col_a.metric(f"{t('price')}/kg", f"₹{order['final_price']:.2f}")
                
                total = order['quantity'] * order['final_price']
                col_b.metric("Total", f"₹{total:,.2f}")
                
                # Status
                status = order['status']
                if status == 'Completed':
                    col_b.success(f"✅ {t('completed')}")
                elif status == 'Pending':
                    col_b.warning("⏳ Pending")
                else:
                    col_b.info(f"📋 {status}")
                
                # Delivery info
                if 'delivery_date' in order and pd.notna(order['delivery_date']):
                    st.caption(f"📅 Delivery: {order['delivery_date']}")
                
                if 'timestamp' in order and pd.notna(order['timestamp']):
                    st.caption(f"🕐 Ordered: {order['timestamp']}")
            
            st.markdown("---")

def render_my_chats_page(user_id, user_type):
    st.title(f"💬 {t('my_chats')}")
    
    chats = read_csv_robust(CHATS_CSV, CHAT_COLS)
    products = get_products_data()
    my_chats = chats[chats[f'{user_type}_id'] == user_id]
    
    if my_chats.empty:
        st.info(t('no_chats'))
        return
    
    unique = my_chats.drop_duplicates(subset=['product_id', 'buyer_id'])
    st.markdown(f"### {len(unique)} Active Conversations")
    
    for _, chat in unique.iterrows():
        prod = products[products['id'] == chat['product_id']]
        if prod.empty:
            continue
        
        p = prod.iloc[0]
        convo = my_chats[(my_chats['product_id'] == chat['product_id']) & (my_chats['buyer_id'] == chat['buyer_id'])].sort_values('chat_id')
        last = convo.tail(1).iloc[0]
        msg_count = len(convo)
        
        # Get other party info
        if user_type == 'farmer':
            other_df = get_users_data('buyer')
            other = other_df[other_df['id'] == chat['buyer_id']]
        else:
            other_df = get_users_data('farmer')
            other = other_df[other_df['id'] == chat['farmer_id']]
        
        other_name = other.iloc[0]['name'] if not other.empty else "Unknown"
        
        # Mobile-optimized chat card
        with st.container():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**{p['product_name']}**")
                st.caption(f"💬 With: {other_name}")
                st.caption(f"📨 {msg_count} messages")
                
                # Last message preview
                last_msg = last['message'][:40] + "..." if len(last['message']) > 40 else last['message']
                st.caption(f"💭 {last_msg}")
                
                # Status
                status = last['negotiation_status']
                if status == 'deal_finalized':
                    st.success("✅ Completed")
                elif status == 'price_accepted':
                    st.info("🤝 Price Agreed")
                elif status == 'quantity_requested':
                    st.warning("📦 Pending")
                else:
                    st.caption("💬 Ongoing")
            
            with col2:
                st.caption(f"🕐 {last.get('timestamp', 'Recently')}")
                
                if st.button("Open", key=f"open_{chat['chat_id']}", use_container_width=True, type="primary"):
                    st.session_state.page = 'My Listings' if user_type == 'farmer' else 'Marketplace'
                    st.session_state.chat_view = {'product_id': chat['product_id'], 'buyer_id': chat['buyer_id']}
                    st.rerun()
            
            st.markdown("---")

# Enhanced mobile-optimized listing page
def render_my_listings_page(farmer_id):
    st.title(f"📝 {t('my_listings')}")
    
    my_listings = get_products_data()[get_products_data()['farmer_id'] == farmer_id]
    
    if my_listings.empty:
        st.info("🌱 No products listed yet!")
        if st.button("➕ List Your First Product", type="primary", use_container_width=True):
            st.session_state.page = "List New Product"
            st.rerun()
        return
    
    if 'chat_view' in st.session_state and st.session_state.chat_view:
        # Handle chat view
        pid = st.session_state.chat_view['product_id']
        
        if st.button("⬅️ Back to Listings", use_container_width=True):
            st.session_state.chat_view = None
            st.rerun()
        
        # Check if buyer_id is specified
        if 'buyer_id' in st.session_state.chat_view and st.session_state.chat_view['buyer_id'] != 0:
            # Show specific conversation
            render_negotiation_chat_page(pid, st.session_state.chat_view['buyer_id'])
        else:
            # Show list of all conversations for this product (farmer view)
            st.markdown("### 💬 Select a Conversation")
            
            chats = read_csv_robust(CHATS_CSV, CHAT_COLS)
            product_chats = chats[chats['product_id'] == pid]
            
            if product_chats.empty:
                st.info("👋 No conversations yet for this product.")
            else:
                # Get unique buyers who chatted about this product
                unique_buyers = product_chats['buyer_id'].unique()
                buyers_df = get_users_data('buyer')
                
                st.markdown(f"Found {len(unique_buyers)} conversation(s)")
                st.markdown("---")
                
                for buyer_id in unique_buyers:
                    buyer_chats = product_chats[product_chats['buyer_id'] == buyer_id].sort_values('chat_id')
                    last_msg = buyer_chats.tail(1).iloc[0]
                    
                    buyer = buyers_df[buyers_df['id'] == buyer_id]
                    buyer_name = buyer.iloc[0]['name'] if not buyer.empty else f"Buyer #{buyer_id}"
                    
                    with st.container():
                        col1, col2 = st.columns([3, 1])
                        
                        with col1:
                            st.markdown(f"**👤 {buyer_name}**")
                            st.caption(f"📨 {len(buyer_chats)} messages")
                            
                            # Last message preview
                            preview = last_msg['message'][:50] + "..." if len(last_msg['message']) > 50 else last_msg['message']
                            st.caption(f"💬 {preview}")
                            
                            # Status badge
                            status = last_msg['negotiation_status']
                            if status == 'deal_finalized':
                                st.success("✅ Deal Finalized")
                            elif status == 'price_accepted':
                                st.info("🤝 Price Agreed")
                            elif status == 'quantity_requested':
                                st.warning("📦 Awaiting Approval")
                            else:
                                st.caption("💬 Ongoing")
                        
                        with col2:
                            if st.button("Open Chat", key=f"openchat_{buyer_id}", use_container_width=True, type="primary"):
                                st.session_state.chat_view = {'product_id': pid, 'buyer_id': buyer_id}
                                st.rerun()
                        
                        st.markdown("---")
    
    else:
        st.markdown(f"### Managing {len(my_listings)} Products")
        
        # Mobile-friendly tabs
        tab1, tab2 = st.tabs(["🟢 Active", "🔴 Sold"])
        
        with tab1:
            active = my_listings[my_listings['status'] == 'Available']
            
            if active.empty:
                st.info("No active listings.")
            else:
                for _, row in active.iterrows():
                    with st.container():
                        col1, col2 = st.columns([1, 2])
                        
                        with col1:
                            if os.path.exists(row['image_path']):
                                st.image(row['image_path'], use_container_width=True)
                            else:
                                st.image('https://placehold.co/200x150/222/FFF?text=No+Image', use_container_width=True)
                        
                        with col2:
                            st.markdown(f"### {row['product_name']}")
                            st.caption(f"🌾 {row['category']}")
                            
                            col_a, col_b = st.columns(2)
                            col_a.metric("Price", f"₹{row['price']:.2f}/kg")
                            col_a.metric("Stock", f"{row['quantity']} kg")
                            
                            # Quality badge
                            if 'quality_score' in row and pd.notna(row['quality_score']):
                                quality_color = QUALITY_SCORES.get(row['quality_score'], QUALITY_SCORES['Average'])['color']
                                col_b.markdown(f"<span style='color: {quality_color};'>🏆 {row['quality_score']}</span>", unsafe_allow_html=True)
                            
                            # Negotiations count
                            chats = read_csv_robust(CHATS_CSV, CHAT_COLS)
                            unique_chats = len(chats[chats['product_id'] == row['id']]['buyer_id'].unique()) if not chats.empty else 0
                            col_b.metric("Chats", unique_chats)
                            
                            if st.button("💬 View Chats", key=f"view_{row['id']}", use_container_width=True, type="primary"):
                                st.session_state.chat_view = {'product_id': row['id']}
                                st.rerun()
                        
                        st.markdown("---")
        
        with tab2:
            sold = my_listings[my_listings['status'] == 'Sold']
            
            if sold.empty:
                st.info("No sold products yet.")
            else:
                for _, row in sold.iterrows():
                    with st.container():
                        col1, col2 = st.columns([1, 2])
                        
                        with col1:
                            if os.path.exists(row['image_path']):
                                st.image(row['image_path'], use_container_width=True)
                            else:
                                st.image('https://placehold.co/200x150/222/FFF?text=No+Image', use_container_width=True)
                        
                        with col2:
                            st.markdown(f"### {row['product_name']}")
                            st.caption(f"Sold at: ₹{row['price']:.2f}/kg")
                            st.success("✅ Sold Out")
                        
                        st.markdown("---")

# Enhanced product listing page
def render_list_product_page(farmer_id):
    st.title(f"➕ {t('list_new_product')}")
    st.markdown("*Add your fresh produce to the marketplace*")
    
    with st.form("new_product_form", clear_on_submit=True):
        # Mobile-optimized layout
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("साप Product Image")
            image = st.file_uploader("Upload Photo", type=['png', 'jpg', 'jpeg'], help="Clear, high-quality image")
            if image:
                st.image(image, caption="Preview", use_container_width=True)
        
        with col2:
            st.markdown("#### 📝 Product Details")
            name = st.text_input("Product Name *", placeholder="e.g., Organic Onions")
            category = st.selectbox("Category *", ["Vegetable", "Fruit", "Grain", "Spice", "Pulses", "Other"])
            
            col_a, col_b = st.columns(2)
            with col_a:
                price = st.number_input("Price/kg (₹) *", min_value=0.1, step=0.5, help="Market competitive price")
            with col_b:
                quantity = st.number_input("Quantity (kg) *", min_value=1, step=1, help="Available stock")
            
            quality_score = st.selectbox("Quality Grade", ["Excellent", "Good", "Average"])
            
            # Advanced options
            with st.expander("🔧 Advanced Options"):
                harvest_date = st.date_input("Harvest Date", value=datetime.now().date())
                organic = st.checkbox("Organic Certified")
                pesticide_free = st.checkbox("Pesticide Free")
        
        description = st.text_area("Description (Optional)", placeholder="Additional details about quality, storage, certifications...", height=80)
        
        # Submit button
        submit = st.form_submit_button("📤 List Product", use_container_width=True, type="primary")
        
        if submit:
            if not image:
                st.error("📸 Please upload a product image.")
            elif not name:
                st.error("📝 Please enter a product name.")
            elif price <= 0:
                st.error("💰 Please enter a valid price.")
            elif quantity <= 0:
                st.error("📦 Please enter a valid quantity.")
            else:
                # Add product with quality score
                add_product(farmer_id, name, category, price, quantity, image, quality_score)
                st.success("🎉 Product listed successfully!")
                time.sleep(1)
                st.session_state.page = "My Listings"
                st.rerun()
    
    # Tips for better listings
    with st.expander("💡 Tips for Better Sales"):
        st.markdown("""
        ### 📈 Boost Your Sales:
        
        📸 **Photography Tips:**
        - Use natural lighting
        - Show the product clearly
        - Include size reference
        
        💰 **Pricing Strategy:**
        - Research market rates
        - Consider quality premium
        - Offer competitive prices
        
        📝 **Description Best Practices:**
        - Mention certifications
        - Highlight quality features
        - Include storage instructions
        
        🏆 **Quality Matters:**
        - Higher grades get better prices
        - Maintain freshness
        - Proper post-harvest handling
        """)

# Main Application Controller
def main():
    initialize_data()
    
    # Initialize session state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'page' not in st.session_state:
        st.session_state.page = "Dashboard"
    if 'chat_view' not in st.session_state:
        st.session_state.chat_view = None
    if 'language' not in st.session_state:
        st.session_state.language = 'en'
    
    if not st.session_state.logged_in:
        apply_custom_theme()
        render_login_page()
    else:
        apply_custom_theme(st.session_state.user_type)
        render_mobile_header()
        render_mobile_sidebar()
        
        user_id = st.session_state.user_info['id']
        user_type = st.session_state.user_type
        page = st.session_state.page
        
        # Route to appropriate page
        if page == "Dashboard":
            render_mobile_dashboard(user_id, user_type)
        elif page == "My Orders":
            render_my_orders_page(user_id, user_type)
        elif page == "My Chats":
            render_my_chats_page(user_id, user_type)
        elif page == "Marketplace" and user_type == 'buyer':
            render_marketplace_page(user_id)
        elif page == "My Listings" and user_type == 'farmer':
            render_my_listings_page(user_id)
        elif page == "List New Product" and user_type == 'farmer':
            render_list_product_page(user_id)
        elif page == "AI Crop Advisor" and user_type == 'farmer':
            render_ai_crop_advisor_page()
        elif page == "Virtual Warehouse" and user_type == 'farmer':
            render_virtual_warehouse_page(user_id)
        elif page == "Price Predictor" and user_type == 'farmer':
            render_price_predictor_page()
        elif page == "Quality Scanner" and user_type == 'buyer':
            render_quality_scanner_page()
        elif page == "Smart Contracts" and user_type == 'buyer':
            render_smart_contracts_page(user_id)
        else:
            st.session_state.page = "Dashboard"
            st.rerun()
import streamlit as st

# Hide unwanted text or icons in the sidebar
hide_overlay = """
    <style>
    [data-testid="stSidebar"] div:has(> span[data-baseweb="icon"]) {
        overflow: hidden !important;
    }
    /* Hide specific text if it still appears */
    div:contains("keyboard_double_arrow_right") {
        display: none !important;
    }
    </style>
"""
st.markdown(hide_overlay, unsafe_allow_html=True)


if __name__ == "__main__":
    main()