# =============================================
# VC Brain — Supabase Database Client with In-Memory Fallback
# =============================================
import os
import uuid
from datetime import datetime
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

_client: Client | None = None
_use_in_memory = False

# ── In-Memory Database Storage ──
_in_memory_db = {
    "startups": [],
    "founders": [],
    "founder_startups": [],
    "applications": [],
    "claims": [],
    "trust_scores": [],
    "evidence_links": [],
    "opportunity_scores": [],
    "memos": [],
    "outbound_signals": [],
    "outreach_events": [],
    "users": [],
    "founder_scores": [],
    "sourcing_channels": [
        {"id": "github", "name": "GitHub Trending", "type": "code", "signals_generated": 0, "deals_funded": 0, "quality_score": 50, "active": True},
        {"id": "producthunt", "name": "ProductHunt Launches", "type": "launch", "signals_generated": 0, "deals_funded": 0, "quality_score": 50, "active": True},
        {"id": "devpost", "name": "Devpost Hackathons", "type": "hackathon", "signals_generated": 0, "deals_funded": 0, "quality_score": 50, "active": True},
        {"id": "arxiv", "name": "arXiv Papers", "type": "research", "signals_generated": 0, "deals_funded": 0, "quality_score": 50, "active": True}
    ],
    "deals": []
}


# Initialize Supabase client or fall back
try:
    if SUPABASE_URL and SUPABASE_KEY and not SUPABASE_KEY.startswith("sb_secret_"):
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
        # Verify connectivity
        _client.table("users").select("id").limit(1).execute()
        print("Connected to Supabase successfully.")
    else:
        raise ValueError("Using placeholder credentials or incomplete configuration.")
except Exception as e:
    _use_in_memory = True
    print(f"Supabase connection could not be established ({e}). Falling back to In-Memory Database.")

def get_supabase() -> Client:
    global _client, _use_in_memory
    if _client is None and not _use_in_memory:
        try:
            _client = create_client(SUPABASE_URL, SUPABASE_KEY)
        except Exception:
            _use_in_memory = True
    return _client


# ── CRUD Helpers ──

def insert_startup(name: str, website: str = "", sector: str = "", stage: str = "", geography: str = "") -> dict:
    if _use_in_memory:
        new_startup = {
            "id": str(uuid.uuid4()),
            "name": name,
            "website": website,
            "sector": sector,
            "stage": stage,
            "geography": geography,
            "created_at": datetime.utcnow().isoformat()
        }
        _in_memory_db["startups"].append(new_startup)
        return new_startup
        
    sb = get_supabase()
    result = sb.table("startups").insert({
        "name": name, "website": website, "sector": sector,
        "stage": stage, "geography": geography
    }).execute()
    return result.data[0] if result.data else {}

def insert_founder(name: str, email: str = "", linkedin_url: str = "", github_url: str = "", twitter_url: str = "", bio: str = "", location: str = "") -> dict:
    if _use_in_memory:
        new_founder = {
            "id": str(uuid.uuid4()),
            "name": name,
            "email": email,
            "linkedin_url": linkedin_url,
            "github_url": github_url,
            "twitter_url": twitter_url,
            "bio": bio,
            "location": location,
            "created_at": datetime.utcnow().isoformat()
        }
        _in_memory_db["founders"].append(new_founder)
        return new_founder

    sb = get_supabase()
    result = sb.table("founders").insert({
        "name": name, "email": email, "linkedin_url": linkedin_url,
        "github_url": github_url, "twitter_url": twitter_url,
        "bio": bio, "location": location
    }).execute()
    return result.data[0] if result.data else {}

def link_founder_startup(founder_id: str, startup_id: str, role: str = "founder"):
    if _use_in_memory:
        _in_memory_db["founder_startups"].append({
            "founder_id": founder_id,
            "startup_id": startup_id,
            "role": role
        })
        return
        
    sb = get_supabase()
    sb.table("founder_startups").insert({
        "founder_id": founder_id, "startup_id": startup_id, "role": role
    }).execute()

def insert_application(startup_id: str, source_type: str = "inbound", raw_text: str = "", deck_url: str = "") -> dict:
    if _use_in_memory:
        new_app = {
            "id": str(uuid.uuid4()),
            "startup_id": startup_id,
            "source_type": source_type,
            "raw_text": raw_text,
            "deck_url": deck_url,
            "status": "screening",
            "submitted_at": datetime.utcnow().isoformat()
        }
        _in_memory_db["applications"].append(new_app)
        return new_app
        
    sb = get_supabase()
    result = sb.table("applications").insert({
        "startup_id": startup_id, "source_type": source_type,
        "raw_text": raw_text, "deck_url": deck_url, "status": "screening"
    }).execute()
    return result.data[0] if result.data else {}

def update_application_status(app_id: str, status: str):
    if _use_in_memory:
        for app in _in_memory_db["applications"]:
            if app["id"] == app_id:
                app["status"] = status
                break
        return
        
    sb = get_supabase()
    sb.table("applications").update({"status": status}).eq("id", app_id).execute()

def update_application_fields(app_id: str, fields: dict):
    if _use_in_memory:
        for app in _in_memory_db["applications"]:
            if app["id"] == app_id:
                app.update(fields)
                break
        return

    sb = get_supabase()
    sb.table("applications").update(fields).eq("id", app_id).execute()

def insert_claim(application_id: str, claim_type: str, statement: str, source: str) -> dict:
    if _use_in_memory:
        new_claim = {
            "id": str(uuid.uuid4()),
            "application_id": application_id,
            "claim_type": claim_type,
            "statement": statement,
            "source": source
        }
        _in_memory_db["claims"].append(new_claim)
        return new_claim
        
    sb = get_supabase()
    result = sb.table("claims").insert({
        "application_id": application_id, "claim_type": claim_type,
        "statement": statement, "source": source
    }).execute()
    return result.data[0] if result.data else {}

def insert_trust_score(claim_id: str, score: float, reasoning: str) -> dict:
    if _use_in_memory:
        new_ts = {
            "id": str(uuid.uuid4()),
            "claim_id": claim_id,
            "score": score,
            "reasoning": reasoning
        }
        _in_memory_db["trust_scores"].append(new_ts)
        return new_ts
        
    sb = get_supabase()
    result = sb.table("trust_scores").insert({
        "claim_id": claim_id, "score": score, "reasoning": reasoning
    }).execute()
    return result.data[0] if result.data else {}

def insert_evidence_link(claim_id: str, source_url: str, excerpt: str, reliability_weight: float = 0.7) -> dict:
    if _use_in_memory:
        new_el = {
            "id": str(uuid.uuid4()),
            "claim_id": claim_id,
            "source_url": source_url,
            "excerpt": excerpt,
            "reliability_weight": reliability_weight
        }
        _in_memory_db["evidence_links"].append(new_el)
        return new_el
        
    sb = get_supabase()
    result = sb.table("evidence_links").insert({
        "claim_id": claim_id, "source_url": source_url,
        "excerpt": excerpt, "reliability_weight": reliability_weight
    }).execute()
    return result.data[0] if result.data else {}

def insert_opportunity_scores(application_id: str, scores: dict) -> dict:
    if _use_in_memory:
        new_scores = {
            "id": str(uuid.uuid4()),
            "application_id": application_id,
            **scores
        }
        _in_memory_db["opportunity_scores"] = [x for x in _in_memory_db["opportunity_scores"] if x["application_id"] != application_id]
        _in_memory_db["opportunity_scores"].append(new_scores)
        return new_scores
        
    sb = get_supabase()
    result = sb.table("opportunity_scores").insert({
        "application_id": application_id, **scores
    }).execute()
    return result.data[0] if result.data else {}

def insert_memo(application_id: str, content_json: dict, recommendation: str) -> dict:
    if _use_in_memory:
        new_memo = {
            "id": str(uuid.uuid4()),
            "application_id": application_id,
            "content_json": content_json,
            "recommendation": recommendation,
            "generated_at": datetime.utcnow().isoformat()
        }
        _in_memory_db["memos"] = [x for x in _in_memory_db["memos"] if x["application_id"] != application_id]
        _in_memory_db["memos"].append(new_memo)
        return new_memo
        
    sb = get_supabase()
    result = sb.table("memos").insert({
        "application_id": application_id,
        "content_json": content_json,
        "recommendation": recommendation
    }).execute()
    return result.data[0] if result.data else {}

def insert_outbound_signal(source: str, signal_type: str, title: str, description: str, url: str, strength: float, founder_id: str = None) -> dict:
    if _use_in_memory:
        new_signal = {
            "id": str(uuid.uuid4()),
            "source": source,
            "signal_type": signal_type,
            "title": title,
            "description": description,
            "url": url,
            "strength": strength,
            "founder_id": founder_id,
            "discovered_at": datetime.utcnow().isoformat()
        }
        _in_memory_db["outbound_signals"].append(new_signal)
        return new_signal
        
    sb = get_supabase()
    data = {
        "source": source, "signal_type": signal_type, "title": title,
        "description": description, "url": url, "strength": strength
    }
    if founder_id:
        data["founder_id"] = founder_id
    result = sb.table("outbound_signals").insert(data).execute()
    return result.data[0] if result.data else {}

def insert_founder_score(founder_id: str, scores: dict) -> dict:
    if _use_in_memory:
        new_scores = {
            "founder_id": founder_id,
            **scores,
            "updated_at": datetime.utcnow().isoformat()
        }
        _in_memory_db["founder_scores"] = [x for x in _in_memory_db["founder_scores"] if x["founder_id"] != founder_id]
        _in_memory_db["founder_scores"].append(new_scores)
        return new_scores
        
    sb = get_supabase()
    result = sb.table("founder_scores").upsert({
        "founder_id": founder_id, **scores
    }).execute()
    return result.data[0] if result.data else {}

# ── User Profile Helpers ──
def get_user_by_email(email: str) -> dict:
    email = email.strip().lower()
    if _use_in_memory:
        for u in _in_memory_db["users"]:
            if u["email"].strip().lower() == email:
                return u
        return {}
        
    sb = get_supabase()
    result = sb.table("users").select("*").eq("email", email).execute()
    return result.data[0] if result.data else {}

def get_users_by_role(role: str) -> list:
    if _use_in_memory:
        return [u for u in _in_memory_db["users"] if u.get("role") == role and u.get("onboarded")]
    sb = get_supabase()
    result = sb.table("users").select("*").eq("role", role).eq("onboarded", True).execute()
    return result.data or []

def search_investor_users(query: str) -> list:
    q = query.strip().lower()
    investors = get_users_by_role("investor")
    if not q:
        return investors
    results = []
    for user in investors:
        haystack = " ".join([
            user.get("name", ""),
            user.get("email", ""),
        ]).lower()
        if q in haystack:
            results.append(user)
    return results

def upsert_user(email: str, name: str, avatar_url: str, role: str = "investor", onboarded: bool = False) -> dict:
    email = email.strip().lower()
    if _use_in_memory:
        existing = get_user_by_email(email)
        if existing:
            existing["name"] = name
            existing["avatar_url"] = avatar_url
            existing["role"] = role
            existing["onboarded"] = onboarded
            return existing
        else:
            new_user = {
                "email": email,
                "name": name,
                "avatar_url": avatar_url,
                "role": role,
                "onboarded": onboarded
            }
            _in_memory_db["users"].append(new_user)
            return new_user

    sb = get_supabase()
    existing = get_user_by_email(email)
    if existing:
        result = sb.table("users").update({
            "name": name, "avatar_url": avatar_url, "role": role, "onboarded": onboarded
        }).eq("email", email).execute()
    else:
        result = sb.table("users").insert({
            "email": email, "name": name, "avatar_url": avatar_url, "role": role, "onboarded": onboarded
        }).execute()
    return result.data[0] if result.data else {}

# ── Message / Pitch Helpers ──
def insert_pitch(founder_id: str, investor_id: str, message: str) -> dict:
    if _use_in_memory:
        new_event = {
            "id": str(uuid.uuid4()),
            "founder_id": founder_id,
            "channel": investor_id,
            "message": message,
            "status": "sent",
            "created_at": datetime.utcnow().isoformat()
        }
        _in_memory_db["outreach_events"].append(new_event)
        return new_event
        
    sb = get_supabase()
    result = sb.table("outreach_events").insert({
        "founder_id": founder_id,
        "channel": investor_id, # investor user id
        "message": message,
        "status": "sent"
    }).execute()
    return result.data[0] if result.data else {}

def update_pitch_status(pitch_id: str, status: str) -> dict:
    if _use_in_memory:
        for event in _in_memory_db["outreach_events"]:
            if event["id"] == pitch_id:
                event["status"] = status
                return event
        return {}
        
    sb = get_supabase()
    result = sb.table("outreach_events").update({
        "status": status
    }).eq("id", pitch_id).execute()
    return result.data[0] if result.data else {}

def get_pitches_for_investor(investor_id: str) -> list:
    if _use_in_memory:
        pitches = []
        for pitch in _in_memory_db["outreach_events"]:
            if pitch["channel"] == investor_id:
                p_copy = pitch.copy()
                p_copy["founders"] = next((f for f in _in_memory_db["founders"] if f["id"] == pitch["founder_id"]), None)
                pitches.append(p_copy)
        return pitches
        
    sb = get_supabase()
    result = sb.table("outreach_events").select("*, founders(*)").eq("channel", investor_id).execute()
    return result.data or []

def get_pitches_for_founder(founder_id: str) -> list:
    if _use_in_memory:
        return [p for p in _in_memory_db["outreach_events"] if p["founder_id"] == founder_id]
        
    sb = get_supabase()
    result = sb.table("outreach_events").select("*").eq("founder_id", founder_id).execute()
    return result.data or []

# ── Read Helpers ──

def get_all_applications() -> list:
    if _use_in_memory:
        res = []
        for app in _in_memory_db["applications"]:
            app_copy = app.copy()
            app_copy["startups"] = next((s for s in _in_memory_db["startups"] if s["id"] == app["startup_id"]), None)
            res.append(app_copy)
        res.sort(key=lambda x: x.get("submitted_at", ""), reverse=True)
        return res
        
    sb = get_supabase()
    result = sb.table("applications").select("*, startups(*)").order("submitted_at", desc=True).execute()
    return result.data or []

def get_application(app_id: str) -> dict:
    if _use_in_memory:
        for app in _in_memory_db["applications"]:
            if app["id"] == app_id:
                app_copy = app.copy()
                app_copy["startups"] = next((s for s in _in_memory_db["startups"] if s["id"] == app["startup_id"]), None)
                app_copy["opportunity_scores"] = next((o for o in _in_memory_db["opportunity_scores"] if o["application_id"] == app_id), None)
                app_copy["memos"] = next((m for m in _in_memory_db["memos"] if m["application_id"] == app_id), None)
                return app_copy
        return {}
        
    sb = get_supabase()
    result = sb.table("applications").select("*, startups(*), opportunity_scores(*), memos(*)").eq("id", app_id).execute()
    return result.data[0] if result.data else {}

def get_claims_for_app(app_id: str) -> list:
    if _use_in_memory:
        res = []
        for claim in _in_memory_db["claims"]:
            if claim["application_id"] == app_id:
                claim_copy = claim.copy()
                claim_copy["trust_scores"] = [ts for ts in _in_memory_db["trust_scores"] if ts["claim_id"] == claim["id"]]
                claim_copy["evidence_links"] = [el for el in _in_memory_db["evidence_links"] if el["claim_id"] == claim["id"]]
                res.append(claim_copy)
        return res
        
    sb = get_supabase()
    result = sb.table("claims").select("*, trust_scores(*), evidence_links(*)").eq("application_id", app_id).execute()
    return result.data or []

def get_all_founders() -> list:
    if _use_in_memory:
        res = []
        for f in _in_memory_db["founders"]:
            f_copy = f.copy()
            f_copy["founder_scores"] = [fs for fs in _in_memory_db["founder_scores"] if fs["founder_id"] == f["id"]]
            f_copy["trust_scores"] = [ts for ts in _in_memory_db["trust_scores"] if ts.get("founder_id") == f["id"]]
            # Attach startups via junction
            f_copy["startups"] = []
            for fs_rel in _in_memory_db["founder_startups"]:
                if fs_rel["founder_id"] == f["id"]:
                    st = next((s for s in _in_memory_db["startups"] if s["id"] == fs_rel["startup_id"]), None)
                    if st:
                        f_copy["startups"].append(st)
            res.append(f_copy)
        res.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return res
        
    sb = get_supabase()
    result = sb.table("founders").select("*, founder_scores(*), trust_scores(*)").order("created_at", desc=True).execute()
    return result.data or []

def get_founder(founder_id: str) -> dict:
    if _use_in_memory:
        for f in _in_memory_db["founders"]:
            if f["id"] == founder_id:
                f_copy = f.copy()
                f_copy["founder_scores"] = [fs for fs in _in_memory_db["founder_scores"] if fs["founder_id"] == founder_id]
                f_copy["trust_scores"] = [ts for ts in _in_memory_db["trust_scores"] if ts.get("founder_id") == founder_id]
                linked = []
                f_copy["startups"] = []
                for fs_rel in _in_memory_db["founder_startups"]:
                    if fs_rel["founder_id"] == founder_id:
                        rel_copy = fs_rel.copy()
                        st = next((s for s in _in_memory_db["startups"] if s["id"] == fs_rel["startup_id"]), None)
                        rel_copy["startups"] = st
                        linked.append(rel_copy)
                        if st:
                            f_copy["startups"].append(st)
                f_copy["founder_startups"] = linked
                return f_copy
        return {}
        
    sb = get_supabase()
    result = sb.table("founders").select("*, founder_scores(*), trust_scores(*), founder_startups(*, startups(*))").eq("id", founder_id).execute()
    return result.data[0] if result.data else {}

def get_memo_for_app(app_id: str) -> dict:
    if _use_in_memory:
        for m in _in_memory_db["memos"]:
            if m["application_id"] == app_id:
                return m
        return {}
        
    sb = get_supabase()
    result = sb.table("memos").select("*").eq("application_id", app_id).execute()
    return result.data[0] if result.data else {}

def get_scores_for_app(app_id: str) -> dict:
    if _use_in_memory:
        for o in _in_memory_db["opportunity_scores"]:
            if o["application_id"] == app_id:
                return o
        return {}
        
    sb = get_supabase()
    result = sb.table("opportunity_scores").select("*").eq("application_id", app_id).execute()
    return result.data[0] if result.data else {}

def get_all_outbound_signals() -> list:
    if _use_in_memory:
        return _in_memory_db["outbound_signals"]
    sb = get_supabase()
    result = sb.table("outbound_signals").select("*").order("discovered_at", desc=True).execute()
    return result.data or []

# ── Sourcing Network Intelligence ──

def get_sourcing_channels() -> list:
    if _use_in_memory:
        return _in_memory_db["sourcing_channels"]
    sb = get_supabase()
    try:
        result = sb.table("sourcing_channels").select("*").execute()
        return result.data or []
    except Exception:
        # Fallback if table doesn't exist in user's Supabase yet
        return _in_memory_db["sourcing_channels"]

def increment_channel_signal(channel_id: str):
    if _use_in_memory:
        for ch in _in_memory_db["sourcing_channels"]:
            if ch["id"] == channel_id:
                ch["signals_generated"] += 1
                return
    else:
        try:
            sb = get_supabase()
            # Fetch current
            res = sb.table("sourcing_channels").select("signals_generated").eq("id", channel_id).execute()
            if res.data:
                curr = res.data[0].get("signals_generated", 0)
                sb.table("sourcing_channels").update({"signals_generated": curr + 1}).eq("id", channel_id).execute()
        except Exception:
            pass

def register_deal_feedback(channel_id: str, startup_id: str, founder_id: str = None) -> dict:
    if _use_in_memory:
        deal = {
            "id": str(uuid.uuid4()),
            "channel_id": channel_id,
            "startup_id": startup_id,
            "founder_id": founder_id,
            "created_at": datetime.utcnow().isoformat()
        }
        _in_memory_db["deals"].append(deal)
        for ch in _in_memory_db["sourcing_channels"]:
            if ch["id"] == channel_id:
                ch["deals_funded"] += 1
                # Recalculate quality score: base 50, +20 per deal, -1 per empty signal
                ch["quality_score"] = min(100, max(0, 50 + (ch["deals_funded"] * 20) - (ch["signals_generated"] * 1)))
        return deal
    else:
        try:
            sb = get_supabase()
            deal = {
                "channel_id": channel_id,
                "startup_id": startup_id,
                "founder_id": founder_id
            }
            res = sb.table("deals").insert(deal).execute()
            
            # Update channel stats
            ch_res = sb.table("sourcing_channels").select("deals_funded", "signals_generated").eq("id", channel_id).execute()
            if ch_res.data:
                ch_data = ch_res.data[0]
                deals = ch_data.get("deals_funded", 0) + 1
                sigs = ch_data.get("signals_generated", 0)
                quality = min(100, max(0, 50 + (deals * 20) - (sigs * 1)))
                sb.table("sourcing_channels").update({"deals_funded": deals, "quality_score": quality}).eq("id", channel_id).execute()
            return res.data[0] if res.data else deal
        except Exception:
            return {}
