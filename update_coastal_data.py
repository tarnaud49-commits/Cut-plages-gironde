import os
import json
import math
import time
from datetime import datetime, timezone, timedelta
import requests

BEACHES = {
    "verdon": {"nom": "Le Verdon (Pointe de Grave)", "lat": 45.568, "lon": -1.085, "berme": 2.65, "dune": 3.70, "orient": 285, "port": "verdon"},
    "soulac": {"nom": "Soulac-sur-Mer", "lat": 45.515, "lon": -1.132, "berme": 2.60, "dune": 3.65, "orient": 282, "port": "verdon"},
    "amélie": {"nom": "Soulac (L'Amélie)", "lat": 45.485, "lon": -1.142, "berme": 2.60, "dune": 3.65, "orient": 281, "port": "verdon"},
    "montalivet": {"nom": "Vendays-Montalivet", "lat": 45.378, "lon": -1.161, "berme": 2.75, "dune": 3.95, "orient": 280, "port": "verdon"},
    "hourtin": {"nom": "Hourtin Plage", "lat": 45.221, "lon": -1.178, "berme": 2.85, "dune": 4.15, "orient": 278, "port": "ferret"},
    "carcans": {"nom": "Carcans Plage", "lat": 45.085, "lon": -1.192, "berme": 2.90, "dune": 4.25, "orient": 277, "port": "ferret"},
    "lacanau_nord": {"nom": "Lacanau — Plage Nord", "lat": 45.016, "lon": -1.199, "berme": 2.80, "dune": 4.05, "orient": 276, "port": "ferret"},
    "lacanau_centrale": {"nom": "Lacanau — Plage Centrale", "lat": 45.002, "lon": -1.201, "berme": 2.75, "dune": 4.00, "orient": 276, "port": "ferret"},
    "lacanau_sud": {"nom": "Lacanau — Plage Sud", "lat": 44.991, "lon": -1.203, "berme": 2.80, "dune": 4.10, "orient": 276, "port": "ferret"},
    "lacanau_ecureuils": {"nom": "Lacanau — Les Écureuils", "lat": 44.978, "lon": -1.205, "berme": 2.85, "dune": 4.20, "orient": 276, "port": "ferret"},
    "lacanau_supersud": {"nom": "Lacanau — Super Sud", "lat": 44.962, "lon": -1.208, "berme": 2.90, "dune": 4.30, "orient": 275, "port": "ferret"},
    "lacanau_lion": {"nom": "Lacanau — Le Lion", "lat": 44.950, "lon": -1.2095, "berme": 2.90, "dune": 4.30, "orient": 275, "port": "ferret"},
    "lacanau_alexandre": {"nom": "Lacanau — La Alexandre", "lat": 44.938, "lon": -1.211, "berme": 2.92, "dune": 4.35, "orient": 275, "port": "ferret"},
    "porge_gressier": {"nom": "Le Porge — Le Gressier", "lat": 44.915, "lon": -1.212, "berme": 2.95, "dune": 4.40, "orient": 275, "port": "ferret"},
    "porge_centrale": {"nom": "Le Porge — Plage Centrale", "lat": 44.892, "lon": -1.215, "berme": 2.95, "dune": 4.45, "orient": 275, "port": "ferret"},
    "porge_jenny": {"nom": "Le Porge — La Jenny", "lat": 44.862, "lon": -1.219, "berme": 2.92, "dune": 4.35, "orient": 275, "port": "ferret"},
    "grand_crohot": {"nom": "Lège — Le Grand Crohot", "lat": 44.812, "lon": -1.226, "berme": 2.90, "dune": 4.30, "orient": 275, "port": "ferret"},
    "truc_vert": {"nom": "Cap Ferret — Le Truc Vert", "lat": 44.738, "lon": -1.239, "berme": 2.85, "dune": 4.15, "orient": 274, "port": "ferret"},
    "garonne": {"nom": "Cap Ferret — La Garonne", "lat": 44.705, "lon": -1.245, "berme": 2.80, "dune": 4.05, "orient": 274, "port": "ferret"},
    "torchere": {"nom": "Cap Ferret — La Torchère", "lat": 44.675, "lon": -1.251, "berme": 2.75, "dune": 4.00, "orient": 273, "port": "ferret"},
    "horizon": {"nom": "Cap Ferret — L'Horizon", "lat": 44.645, "lon": -1.256, "berme": 2.70, "dune": 3.95, "orient": 272, "port": "ferret"},
    "dunes_ferret": {"nom": "Cap Ferret — Les Dunes", "lat": 44.622, "lon": -1.254, "berme": 2.65, "dune": 3.85, "orient": 272, "port": "ferret"},
    "pointe_ferret": {"nom": "Cap Ferret — La Pointe", "lat": 44.602, "lon": -1.248, "berme": 2.55, "dune": 3.70, "orient": 271, "port": "ferret"},
    "petit_nice": {"nom": "Pyla-sur-Mer — Le Petit Nice", "lat": 44.572, "lon": -1.226, "berme": 2.55, "dune": 3.75, "orient": 270, "port": "arcachon"},
    "la_lagune": {"nom": "Pyla-sur-Mer — La Lagune", "lat": 44.552, "lon": -1.233, "berme": 2.60, "dune": 3.85, "orient": 270, "port": "arcachon"},
    "salie_nord": {"nom": "La Teste — La Salie Nord", "lat": 44.532, "lon": -1.240, "berme": 2.65, "dune": 3.90, "orient": 271, "port": "arcachon"},
    "salie_sud": {"nom": "La Teste — La Salie Sud", "lat": 44.512, "lon": -1.245, "berme": 2.70, "dune": 3.95, "orient": 272, "port": "arcachon"},
    "biscarrosse": {"nom": "Biscarrosse Plage", "lat": 44.448, "lon": -1.254, "berme": 2.80, "dune": 4.10, "orient": 273, "port": "arcachon"}
}
import re

TIDE_CACHE = {}

def fetch_json_retry(url, retries=3):
    req_headers = {"User-Agent": "Observatoire-Littoral-Gironde/3.2"}
    for attempt in range(retries):
        try:
            resp = requests.get(url, headers=req_headers, timeout=30)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            print(f"Tentative {attempt + 1}/{retries} échouée : {e}")
            time.sleep(2 * (attempt + 1))
    return None

def fetch_maree_info_port(port_id):
    if port_id in TIDE_CACHE:
        return TIDE_CACHE[port_id]
    url = "https" + "://maree.info/" + str(port_id)
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        r.raise_for_status()
        clean_txt = re.sub(r'<[^>]+>', ' ', r.text)
        clean_txt = re.sub(r'\s+', ' ', clean_txt)

        days_data = {}
        today = datetime.now(timezone.utc).date()
        for i in range(7):
            target_date = today + timedelta(days=i)
            d_str = target_date.strftime("%Y-%m-%d")
            day_num = f"{target_date.day:02d}"
            next_num = f"{(target_date + timedelta(days=1)).day:02d}"

            pattern = rf'(?:Lun|Mar|Mer|Jeu|Ven|Sam|Dim)\.?\s+{day_num}\b(.*?)(?:(?:Lun|Mar|Mer|Jeu|Ven|Sam|Dim)\.?\s+{next_num}\b|PM\s*:)'
            m = re.search(pattern, clean_txt)
            if m:
                seg = m.group(1)
                times = re.findall(r'\b([0-2][0-9]h[0-5][0-9])\b', seg)
                heights = [float(h.replace(',', '.')) for h in re.findall(r'\b([0-6],[0-9]{2})m\b', seg)]
                coeffs = [int(c) for c in re.findall(r'(?<![0-9,:h])\b(2[0-9]|[3-9][0-9]|1[0-1][0-9]|120)\b(?![0-9,:m])', seg)]

                pm_t, bm_t = [], []
                for t, h in zip(times, heights):
                    if h >= 2.30:
                        pm_t.append(t)
                    else:
                        bm_t.append(t)

                if times and heights:
                    days_data[d_str] = {
                        "coeff": max(coeffs) if coeffs else 75,
                        "max_zh": max(heights),
                        "pm": " / ".join(pm_t) or "--",
                        "bm": " / ".join(bm_t) or "--"
                    }
        print(f"Port {port_id} : {len(days_data)} jours extraits depuis maree.info")
        TIDE_CACHE[port_id] = days_data
        return days_data
    except Exception as e:
        print(f"Erreur lecture maree.info/{port_id} :", e)
        return {}

def get_tide_for_beach(dt_utc, beach_key):
    port_map = {
        "verdon": ("133", 2.75), "soulac": ("133", 2.75), "amélie": ("133", 2.75), "montalivet": ("133", 2.75),
        "petit_nice": ("136", 2.15), "la_lagune": ("136", 2.15),
        "salie_nord": ("137", 2.10), "salie_sud": ("137", 2.10), "biscarrosse": ("137", 2.10)
    }
    port_id, zh_offset = port_map.get(beach_key, ("135", 2.15))
    d_str = dt_utc.strftime("%Y-%m-%d")
    table = fetch_maree_info_port(port_id)
    if d_str in table:
        row = table[d_str]
        return row["coeff"], round(row["max_zh"] - zh_offset, 2), row["pm"], row["bm"]
    return 75, 1.75, "--", "--"

def send_email_alert(alerts_list):
    api_key = os.environ.get("BREVO_API_KEY", "").strip()
    email_to = (os.environ.get("ALERT_EMAIL_TO") or os.environ.get("ALERT_EMAIL") or "").strip()
    if not api_key or not email_to or not alerts_list:
        print("Aucune alerte e-mail envoyée.")
        return

    site_url = "https" + "://tarnaud49-commits.github.io" + "/Cut-plages-gironde/"
    html_body = (
        "<h3>Bulletin de vigilance morphodynamique — Littoral Girondin (48h)</h3>"
        "<ul>" + "".join(f"<li>{item}</li>" for item in alerts_list) + "</ul>"
        f'<p style="margin-top:16px;"><a href="{site_url}" '
        'style="background:#0284c7;color:#ffffff;padding:10px 16px;text-decoration:none;border-radius:6px;font-weight:bold;">'
        "Ouvrir la carte interactive des 28 plages</a></p>"
    )

    payload = {
        "sender": {"name": "Alerte Littoral Gironde", "email": "tarnaud49@gmail.com"},
        "to": [{"email": email_to}],
        "subject": f"⚠️ Vigilance Érosion Gironde ({len(alerts_list)} secteurs en alerte sous 48h)",
        "htmlContent": html_body
    }
    try:
        brevo_url = "https" + "://api.brevo" + ".com/v3/smtp/email"
        r = requests.post(
            brevo_url,
            headers={"api-key": api_key, "Content-Type": "application/json"},
            json=payload,
            timeout=15
        )
        print("Statut envoi Brevo :", r.status_code)
    except Exception as e:
        print("Erreur envoi e-mail :", e)

        print("Statut envoi Brevo :", r.status_code)
    except Exception as e:
        print("Erreur envoi e-mail :", e)

def main():
    now = datetime.now(timezone.utc)
    dates = [(now + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(7)]
    keys = list(BEACHES.keys())
    lats = ",".join(str(BEACHES[k]["lat"]) for k in keys)
    lons_sea = ",".join(str(round(BEACHES[k]["lon"] - 0.02, 4)) for k in keys)
    lons_land = ",".join(str(BEACHES[k]["lon"]) for k in keys)

    host_m = "marine-api" + ".open-meteo.com"
    host_w = "api" + ".open-meteo.com"
    m_url = f"https://{host_m}/v1/marine?latitude={lats}&longitude={lons_sea}&hourly=wave_height,wave_period,wave_direction&forecast_days=7&timezone=Europe%2FParis"
    w_url = f"https://{host_w}/v1/forecast?latitude={lats}&longitude={lons_land}&hourly=wind_speed_10m,wind_direction_10m,surface_pressure&forecast_days=7&timezone=Europe%2FParis"

    marine_raw = fetch_json_retry(m_url)
    weather_raw = fetch_json_retry(w_url)

    marine_list = marine_raw if isinstance(marine_raw, list) else ([marine_raw] if isinstance(marine_raw, dict) else [])
    weather_list = weather_raw if isinstance(weather_raw, list) else ([weather_raw] if isinstance(weather_raw, dict) else [])
    print(f"Données reçues : {len(marine_list)} points houle, {len(weather_list)} points vent")

    beaches_output = {}
    alerts_48h = []

    for key in keys:
        info = BEACHES[key]
        marine = marine_list.pop(0) if marine_list else {}
        weather = weather_list.pop(0) if weather_list else {}
        daily_list = []

        cumulative_energy = 0.0
        for day_idx, d_str in enumerate(dates):
            dt_day = now + timedelta(days=day_idx, hours=12)
            coeff, pm_ngf, pm_times, bm_times = get_tide_for_beach(dt_day, key)
            h_slice = slice(day_idx * 24, (day_idx + 1) * 24)

            if "hourly" in marine and "wave_height" in marine["hourly"]:
                hs_arr = [x if x is not None else 1.5 for x in marine["hourly"]["wave_height"][h_slice]]
                tp_arr = [x if x is not None else 10.0 for x in marine["hourly"]["wave_period"][h_slice]]
                wd_arr = [x for x in marine["hourly"]["wave_direction"][h_slice] if x is not None]
                hs = max(hs_arr) if hs_arr else 1.5
                tp = max(tp_arr) if tp_arr else 10.0
                wave_dir = int(wd_arr[len(wd_arr) // 2]) if wd_arr else 280
            else:
                hs_arr, tp_arr = [1.5] * 24, [10.0] * 24
                hs, tp, wave_dir = 1.5, 10.0, 280

            if "hourly" in weather and "wind_speed_10m" in weather["hourly"]:
                wind_vals = [x for x in weather["hourly"]["wind_speed_10m"][h_slice] if x is not None]
                wdir_vals = [x for x in weather["hourly"]["wind_direction_10m"][h_slice] if x is not None]
                press_vals = [x for x in weather["hourly"]["surface_pressure"][h_slice] if x is not None]
                wind = max(wind_vals) if wind_vals else 20.0
                wind_dir = int(wdir_vals[len(wdir_vals) // 2]) if wdir_vals else 270
                press = min(press_vals) if press_vals else 1015.0
            else:
                wind, wind_dir, press = 20.0, 270, 1015.0

            wind_angle_rad = math.radians(((wind_dir - info["orient"] + 180) % 360) - 180)
            onshore_wind = wind * math.cos(wind_angle_rad)

            surcote_baro = max(0.0, (1015.0 - press) * 0.01)
            wind_setup = max(-0.08, onshore_wind * 0.0045)
            runup = 0.39 * math.sqrt(hs * (1.56 * (tp ** 2)) * 0.048)
            total_water = round(pm_ngf + surcote_baro + wind_setup + runup, 2)

            wave_obliquity = abs(((wave_dir - info["orient"] + 180) % 360) - 180)
            obliquity_factor = 1.25 if 15 <= wave_obliquity <= 60 else 1.0
            wind_cut_factor = 1.0 + max(-0.10, min(0.32, onshore_wind * 0.005))
            effective_power = int(round((hs ** 2) * tp * obliquity_factor * wind_cut_factor))

            # 1. Énergie cumulative glissante (accumulation de fatigue du stock de sable)
            cumulative_energy = round(cumulative_energy * 0.55 + effective_power, 1)

            # 2. Heures réelles de submersion autour de la pleine mer (courbe de marée horaire)
            submersion_hours = 0
            for h_idx in range(min(24, len(hs_arr))):
                tide_curve = pm_ngf - 1.15 * (1.0 - math.cos(2.0 * math.pi * (h_idx % 12.4) / 12.4))
                h_runup = 0.39 * math.sqrt(hs_arr[h_idx] * (1.56 * (tp_arr[h_idx] ** 2)) * 0.048)
                if (tide_curve + surcote_baro + wind_setup + h_runup) >= (info["berme"] - 0.10):
                    submersion_hours += 1

            # 3. Diagnostic d'appauvrissement réel (nécessite durée ou fatigue cumulée)
            dune_attack = (total_water >= (info["dune"] - 0.10)) and (submersion_hours >= 2 or cumulative_energy >= 95)
            cut_estran = (not dune_attack) and (
                (effective_power >= 42 and submersion_hours >= 2) or cumulative_energy >= 78
            )

            is_avere = False
            if day_idx == 0 and "hourly" in marine and "wave_height" in marine["hourly"]:
                current_hour = datetime.now().hour
                past_hs = [x for x in marine["hourly"]["wave_height"][:max(1, current_hour)] if x is not None]
                if past_hs and max(past_hs) >= 2.60 and (dune_attack or cumulative_energy >= 90):
                    is_avere = True

            if is_avere:
                status = "avere"
            elif dune_attack:
                status = "dune"
            elif cut_estran:
                status = "cut"
            else:
                status = "safe"

            if day_idx <= 1 and status != "safe":
                labels_map = {
                    "avere": "APPAUVRISSEMENT AVÉRÉ (Violet)",
                    "dune": "ATTAQUE DUNE DURABLE (Rouge)",
                    "cut": "DÉMAIGRISSEMENT ESTRAN (Bleu)"
                }
                alerts_48h.append(
                    f"<b>{info['nom']}</b> ({d_str}) : {labels_map[status]} — Énergie cumulée {cumulative_energy}, Submersion {submersion_hours}h, Houle {hs}m/{tp}s"
                )

            daily_list.append({
                "date": d_str,
                "hs": round(hs, 2),
                "tp": round(tp, 1),
                "waveDir": wave_dir,
                "wind": round(wind, 1),
                "windDir": wind_dir,
                "coeff": coeff,
                "pmTimes": pm_times,
                "bmTimes": bm_times,
                "totalWater": total_water,
                "effectivePower": effective_power,
                "cumulEnergy": cumulative_energy,
                "submersionHours": submersion_hours,
                "duneAttack": dune_attack,
                "cutEstran": cut_estran,
                "isAvere": is_avere,
                "status": status
            })

        beaches_output[key] = daily_list

    output = {
        "updated_at": now.strftime("%d/%m/%Y %H:%M UTC"),
        "beaches": beaches_output
    }
    with open("data_littoral.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print("Mise à jour terminée pour", len(beaches_output), "plages.")
    send_email_alert(alerts_48h)
    
if __name__ == "__main__":
    main()


