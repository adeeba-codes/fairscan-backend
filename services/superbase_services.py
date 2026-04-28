from supabase import create_client
import os
from dotenv import load_dotenv


load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase credentials not loaded. Check .env file.")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def save_report(report_data: dict):
    result = supabase.table("bias_reports").insert(report_data).execute()
    return result.data[0] if result.data else None

def get_all_reports():
    result = supabase.table("bias_reports")\
        .select("*")\
        .order("created_at", desc=True)\
        .execute()
    return result.data

def get_report_by_id(report_id: str):
    result = supabase.table("bias_reports")\
        .select("*")\
        .eq("id", report_id)\
        .execute()
    return result.data[0] if result.data else None