from __future__ import annotations

def clothing_advice(feels_like: float, precip_type: str | None, precip_prob: int | None, wind_speed_ms: float, uv_index: int | None) -> str:
    adv = []
    t = feels_like

    if t <= -20:
        adv.append("Экстремально холодно: термобельё, пуховик, шапка, шарф, перчатки, тёплая обувь.")
    elif -20 < t <= -10:
        adv.append("Очень холодно: тёплая куртка, шапка, шарф, перчатки.")
    elif -10 < t <= 0:
        adv.append("Холодно: тёплая куртка/пальто, шапка, перчатки.")
    elif 0 < t <= 10:
        adv.append("Прохладно: лёгкая куртка/ветровка, слой под низ.")
    elif 10 < t <= 18:
        adv.append("Тепло: толстовка/лёгкая куртка.")
    elif 18 < t <= 24:
        adv.append("Комфортно: футболка, лёгкие штаны/шорты.")
    else:
        adv.append("Жарко: лёгкая одежда, головной убор, вода.")

    if precip_type in ("rain", "snow") or ((precip_prob or 0) >= 50):
        adv.append("Возьми зонт/дождевик.")
    if wind_speed_ms >= 8:
        adv.append("Ветрозащитная одежда/капюшон.")
    if (precip_type in ("rain", "snow") or (precip_prob or 0) >= 50) and wind_speed_ms >= 6:
        adv.append("Непромокаемая обувь.")
    if (uv_index or 0) >= 6:
        adv.append("Солнцезащитный крем/панама.")

    return " ".join(adv)
