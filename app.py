import streamlit as st
import pandas as pd
import json
import os
import numpy as np
from PIL import Image
from sklearn.neighbors import NearestNeighbors
from sklearn.cluster import KMeans
from textblob import TextBlob
import base64
from datetime import datetime

# PDF
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from io import BytesIO

# =================== CONFIG ===================
st.set_page_config(page_title="SportShop IA – Championne 2025", layout="wide")

st.markdown("""
<style>
    .big-title {font-size: 52px !important; font-weight:bold; text-align:center; color:#FF3366;}
    .subtitle {text-align:center; color:#555; font-size:20px;}

    .gold-border {
        border: 7px solid gold;
        border-radius: 25px;
        padding: 20px;
        background: linear-gradient(45deg, #FFFDE7, #FFD700);
        box-shadow: 0 10px 30px rgba(255,215,0,0.4);
        margin: 20px 0;
    }
    .like-counter {font-size: 32px; color: #FF1493; font-weight: bold;}
    .champion-badge {background: gold; color: black; padding: 5px 15px; border-radius: 20px; font-weight: bold;}
</style>
""", unsafe_allow_html=True)


# =================== DATA ===================
products = pd.read_csv("data/products.csv", encoding="utf-8")

def load_json_safe(path):
    if not os.path.exists(path):
        return {}

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except UnicodeDecodeError:
        pass

    try:
        with open(path, "r", encoding="latin-1") as f:
            raw = f.read()

        raw = raw.encode("latin-1").decode("utf-8", errors="ignore")

        return json.loads(raw)

    except Exception:
        return {}

# Chargement sécurisé
clicks = load_json_safe("data/clicks.json")
reviews = load_json_safe("data/reviews.json")

# PANIER
if "cart" not in st.session_state:
    st.session_state.cart = {}

def add_to_cart(pid):
    st.session_state.cart[pid] = st.session_state.cart.get(pid, 0) + 1



# =================== STARS WITH SMILEY ===================
def stars_smiley(note):
    full = "⭐🙂" * int(note)
    empty = "☆🙂" * (5 - int(note))
    return full + empty


# =================== SENTIMENT ===================
def sentiment_label(text):
    if not text.strip(): return "Neutre"

    text_lower = text.lower()
    positif = ["adore","excellent","parfait","génial","super","top","magnifique","incroyable","bravo","au top"]
    negatif = ["nul","mauvais","déçu","horrible","pire","moche","arnaque","chiant","moyen"]

    score = 0
    if any(w in text_lower for w in positif): score += 3
    if any(w in text_lower for w in negatif): score -= 3

    try:
        score += TextBlob(text_lower).sentiment.polarity * 4
    except: pass

    if score > 0.5: return "Positif 🙂"
    elif score < -0.5: return "Négatif 😠"
    else: return "Neutre 😐"


# =================== PDF GENERATOR ===================
def generate_pdf():
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph("<b>SportShop IA – Avis Clients</b>", styles["Title"]), Spacer(1, 20)]

    data = [["Produit", "Note", "Commentaire", "Sentiment", "Date"]]

    for pid, lst in reviews.items():
        p = products[products["id"] == int(pid)].iloc[0]
        for r in lst:
            data.append([
                p["name"],
                str(r["stars"]),
                r["comment"],
                sentiment_label(r["comment"]),
                datetime.now().strftime("%Y-%m-%d %H:%M")
            ])

    table = Table(data, colWidths=[120, 40, 200, 80, 80])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.gold),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
    ]))

    story.append(table)
    doc.build(story)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf
# =================== BEST PRODUCT ===================
def get_avg_stars(pid):
    lst = reviews.get(pid, [])
    return round(sum(r["stars"] for r in lst) / len(lst), 2) if lst else 0

def get_most_liked_product():
    if not clicks: return None
    best = max(clicks, key=clicks.get)
    if clicks[best] == 0: return None
    row = products[products["id"] == int(best)].iloc[0]
    return {
        "id": best,
        "name": row["name"],
        "category": row["category"],
        "image": row["image"],
        "likes": clicks[best],
        "stars": get_avg_stars(best)
    }

star_product = get_most_liked_product()

st.markdown("<h1 class='big-title'>SportShop IA</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>La boutique la plus intelligente de l'univers</p>", unsafe_allow_html=True)

if star_product:
    st.markdown("<div class='champion-badge'>⭐ PRODUIT LE PLUS AIMÉ ⭐</div>", unsafe_allow_html=True)

    col1, col2 = st.columns([1, 4])
    with col1:
        img = os.path.join("images", star_product["image"])
        st.image(img, use_container_width=True)
        st.markdown(f"<p class='like-counter'>❤️ {star_product['likes']} likes</p>", unsafe_allow_html=True)

    with col2:
        st.markdown("<div class='gold-border'>", unsafe_allow_html=True)
        st.markdown(f"### {star_product['name']}")
        st.markdown(f"**Catégorie :** {star_product['category']}")
        st.markdown(stars_smiley(star_product["stars"]))
        st.markdown("</div>", unsafe_allow_html=True)
"""
SPORTSHOP IA – VERSION FINALE 2025
Produit le plus liké en vedette + contour doré
Export PDF (ReportLab) + CSV
Analyse de sentiment français
Panier, likes, KNN, clustering, tout est là
"""

import streamlit as st
import pandas as pd
import json
import os
import numpy as np
from PIL import Image
from sklearn.neighbors import NearestNeighbors
from sklearn.cluster import KMeans
from textblob import TextBlob
import base64
from datetime import datetime

# --- Vérifie ReportLab (PDF) ---
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    from io import BytesIO
except ImportError:
    st.error("ReportLab n'est pas installé ! Exécute cette commande :")
    st.code("pip install reportlab")
    st.stop()

# ============================= STYLE & CONFIG =============================
st.set_page_config(page_title="SportShop IA – Championne 2025", layout="wide")

st.markdown("""
<style>
    .big-title {
        font-size: 52px !important;
        font-weight:bold;
        text-align:center;
        color:#FF3366;
        margin-bottom:0;
    }
    .subtitle {
        text-align:center;
        color:#555;
        margin-top:-10px;
        font-size:20px;
    }
    .gold-border {
        border: 7px solid gold;
        border-radius: 25px;
        padding: 20px;
        background: linear-gradient(45deg, #FFFDE7, #FFD700);
        box-shadow: 0 10px 30px rgba(255,215,0,0.4);
        margin: 20px 0;
    }
    .like-counter {
        font-size: 32px;
        color: #FF1493;
        font-weight: bold;
    }
    .champion-badge {
        background: gold;
        color: black;
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: bold;
        display:inline-block;
        margin-top:10px;
        margin-bottom:15px;
    }
</style>
""", unsafe_allow_html=True)

# ============================= DONNÉES =============================
products = pd.read_csv("data/products.csv", encoding="utf-8")
clicks = json.load(open("data/clicks.json", "r", encoding="utf-8")) if os.path.exists("data/clicks.json") else {}
reviews = load_json_safe("data/reviews.json")


if "cart" not in st.session_state:
    st.session_state.cart = {}


def add_to_cart(pid: str):
    st.session_state.cart[pid] = st.session_state.cart.get(pid, 0) + 1


# ============================= FONCTIONS =============================
def get_avg_stars(pid: str):
    lst = reviews.get(pid, [])
    return round(sum(r["stars"] for r in lst) / len(lst), 2) if lst else 0.0


def sentiment_label(text: str):
    if not text.strip():
        return "Neutre"
    text_lower = text.lower()
    positif = [
        'adore', 'excellent', 'parfait', 'génial', 'super', 'top',
        'magnifique', 'incroyable', 'nickel', 'love', 'trop bien',
        "j'adore", 'bravo', 'canon', 'waouh', 'au top'
    ]
    negatif = [
        'nul', 'mauvais', 'déçu', 'horrible', 'pire', 'déteste',
        'merde', 'chiant', 'moche', 'raté', 'arnaque', 'déception',
        'nul à chier', 'bof', 'moyen'
    ]
    score = 0
    if any(w in text_lower for w in positif):
        score += 3
    if any(w in text_lower for w in negatif):
        score -= 3
    try:
        bonus = TextBlob(text_lower).sentiment.polarity
        score += bonus * 4
    except Exception:
        pass

    if score > 0.5:
        return "Positif"
    elif score < -0.5:
        return "Négatif"
    else:
        return "Neutre"


def stars_str(note: float):
    # note sur 5 -> étoiles simples ⭐/☆
    n = int(round(note))
    n = max(0, min(5, n))
    full = "⭐" * n
    empty = "☆" * (5 - n)
    return f"{full}{empty} {note:.1f}/5"


# ============================= PRODUIT LE PLUS LIKÉ =============================
def get_most_liked_product():
    if not clicks:
        return None
    best_pid = max(clicks, key=clicks.get)
    if clicks[best_pid] <= 0:
        return None
    row = products[products["id"] == int(best_pid)].iloc[0]
    return {
        "id": best_pid,
        "name": row["name"],
        "category": row["category"],
        "image": row["image"],
        "likes": clicks[best_pid],
        "stars": get_avg_stars(best_pid)
    }


star_product = get_most_liked_product()

# ============================= HEADER AVEC CHAMPION =============================
st.markdown('<h1 class="big-title">SportShop IA</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">La boutique la plus intelligente de l\'univers</p>', unsafe_allow_html=True)



# ============================= EMBEDDINGS =============================
@st.cache_resource
def build_embeddings():
    embs = {}
    for _, row in products.iterrows():
        pid = str(row["id"])
        path = os.path.join("images", row["image"])
        try:
            img = Image.open(path).convert("RGB").resize((64, 64))
            vec = np.array(img).astype("float32").flatten()
            norm = np.linalg.norm(vec)
            embs[pid] = vec / norm if norm > 0 else None
        except Exception:
            embs[pid] = None
    return embs


embeddings = build_embeddings()


# ============================= RECOMMANDATIONS =============================
def recommend_simple(pid: str, k=3):
    base = embeddings.get(pid)
    if base is None:
        return []
    sims = []
    for _, row in products.iterrows():
        oid = str(row["id"])
        if oid == pid:
            continue
        vec = embeddings.get(oid)
        if vec is None:
            continue
        score = float(np.dot(base, vec))
        sims.append((oid, score))
    sims.sort(key=lambda x: x[1], reverse=True)
    return sims[:k]


@st.cache_resource
def build_knn():
    vecs, ids = [], []
    for pid, vec in embeddings.items():
        if vec is not None:
            vecs.append(vec)
            ids.append(pid)
    if len(vecs) < 2:
        return None, []
    knn = NearestNeighbors(n_neighbors=6, metric="cosine")
    knn.fit(vecs)
    return knn, ids


knn_model, knn_ids = build_knn()


def recommend_knn(pid: str, k=4):
    if not knn_model or embeddings.get(pid) is None:
        return []
    vec = embeddings[pid]
    _, indices = knn_model.kneighbors([vec])
    recs = [knn_ids[i] for i in indices[0]]
    return [r for r in recs if r != pid][:k]


# ============================= PDF EXPORT =============================
def generate_pdf():
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("SportShop IA – Avis Clients", styles["Title"]))
    story.append(Spacer(1, 20))

    if not reviews:
        story.append(Paragraph("Aucun avis pour le moment.", styles["Normal"]))
    else:
        data = [["Produit", "Note", "Commentaire", "Sentiment", "Date"]]
        for pid, lst in reviews.items():
            p = products[products["id"] == int(pid)].iloc[0]
            for r in lst:
                data.append([
                    p["name"],
                    f"{r['stars']}/5",
                    r["comment"],
                    sentiment_label(r["comment"]),
                    datetime.now().strftime("%Y-%m-%d %H:%M")
                ])

        table = Table(data, colWidths=[120, 40, 220, 70, 70])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.gold),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        story.append(table)

    doc.build(story)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf


# ============================= NAVIGATION =============================
page = st.sidebar.radio("Navigation", [
    "Catalogue", "Panier", "Tous les avis", "IA avancée", "Clusters IA", "Exporter"
])

# ============================= CATALOGUE =============================
if page == "Catalogue":
    st.subheader("Catalogue produits")
    search = st.text_input("Rechercher un produit ou une catégorie")

    df = products.copy()

    if star_product:
        df = df[df["id"] != int(star_product["id"])]

    # Recherche
    if search:
        df = df[
            df["name"].str.contains(search, case=False, na=False) |
            df["category"].str.contains(search, case=False, na=False)
        ]

    cols = st.columns(4)
    for i, row in df.iterrows():
        with cols[i % 4]:
            pid = str(row["id"])
            likes = clicks.get(pid, 0)
            avg = get_avg_stars(pid)

            # Image
            img_path = os.path.join("images", row["image"])
            if os.path.exists(img_path):
                st.image(img_path, use_container_width=True)
            else:
                st.image("https://via.placeholder.com/300x300/ccc/666?text=No+image",
                         use_container_width=True)

            st.markdown(f"### {row['name']}")
            st.caption(f"ID: `{pid}` • {row['category']}")
            st.markdown(f"**{stars_str(avg)}**")
            st.markdown(f"**❤️ {likes} likes**")

            # Boutons
            c1, c2 = st.columns(2)
            with c1:
                if st.button("❤️ Like", key=f"like_{pid}"):
                    clicks[pid] = likes + 1
                    json.dump(clicks, open("data/clicks.json", "w"), ensure_ascii=False)
                    st.rerun()
            with c2:
                if st.button("🛒 Panier", key=f"cart_{pid}"):
                    add_to_cart(pid)
                    st.success("Ajouté au panier !")

            # Avis
            with st.expander("Laisser un avis"):
                note = st.slider("Note", 1, 5, 5, key=f"note_{pid}")
                com = st.text_area("Ton commentaire", key=f"com_{pid}")
                if st.button("Envoyer", key=f"send_{pid}"):
                    reviews.setdefault(pid, []).append({"stars": note, "comment": com})
                    json.dump(reviews, open("data/reviews.json", "w"), indent=2, ensure_ascii=False)
                    st.success("Avis enregistré !")
                    st.rerun()

            # IA Recos
            with st.expander("Recommandations IA"):
                st.write("**IA simple (texte / image brute)**")
                for oid, score in recommend_simple(pid, 3):
                    p = products[products["id"] == int(oid)].iloc[0]
                    st.write(f"• {p['name']} ({score:.3f})")

                st.write("**IA visuelle (KNN)**")
                recs = recommend_knn(pid, k=4)
                if not recs:
                    st.info("Pas assez d'images pour le KNN.")
                else:
                    for oid in recs:
                        p = products[products["id"] == int(oid)].iloc[0]
                        img2 = os.path.join("images", p["image"])
                        if os.path.exists(img2):
                            st.image(img2, width=80)
                        st.caption(f"**{p['name']}**")


# ============================= PANIER =============================
elif page == "Panier":
    st.subheader("Panier")
    if not st.session_state.cart:
        st.info("Panier vide")
    else:
        total = 0
        for pid, qty in st.session_state.cart.items():
            p = products[products["id"] == int(pid)].iloc[0]
            price = p["price"] if "price" in p and not pd.isna(p["price"]) else 39.90
            subtotal = price * qty
            total += subtotal
            col1, col2, col3 = st.columns([1, 4, 2])
            with col1:
                img = os.path.join("images", p["image"])
                if os.path.exists(img):
                    st.image(img, width=80)
            with col2:
                st.write(f"**{p['name']}** × {qty}")
            with col3:
                st.write(f"{subtotal:.2f} €")
        st.markdown("---")
        st.markdown(f"### Total : **{total:.2f} €**")

# ============================= TOUS LES AVIS =============================
elif page == "Tous les avis":
    st.subheader("Tous les avis clients")
    if not reviews:
        st.info("Aucun avis")
    else:
        for pid, lst in reviews.items():
            p = products[products["id"] == int(pid)].iloc[0]
            st.markdown(f"### {p['name']} (ID {pid})")
            for r in lst:
                stars = stars_str(r["stars"])
                sent = sentiment_label(r["comment"])
                if sent == "Positif":
                    ico = "Très positif 😊"
                elif sent == "Négatif":
                    ico = "Négatif 😡"
                else:
                    ico = "Neutre 😐"
                st.markdown(f"**{stars}**")
                st.markdown(f"**{ico} ({sent})**")
                st.caption(r["comment"])
                st.markdown("---")

# ============================= IA AVANCÉE =============================
elif page == "IA avancée":
    st.subheader("Tester les IA en direct")

    st.markdown("### Analyse de sentiment français (instantanée)")
    txt = st.text_area("Écris ton commentaire ici", height=120)
    if txt.strip():
        res = sentiment_label(txt)
        if res == "Positif":
            st.success(f"SENTIMENT : {res} 😊")
        elif res == "Négatif":
            st.error(f"SENTIMENT : {res} 😡")
        else:
            st.info(f"SENTIMENT : {res} 😐")

    st.markdown("---")
    st.markdown("### Recommandations visuelles (KNN)")
    pid_test = st.number_input("ID du produit", 1, len(products), 1)
    if st.button("Lancer les recommandations visuelles"):
        recs = recommend_knn(str(pid_test), k=6)
        if not recs:
            st.error("Pas assez d’images pour le KNN.")
        else:
            cols = st.columns(6)
            for i, oid in enumerate(recs):
                with cols[i]:
                    p = products[products["id"] == int(oid)].iloc[0]
                    img = os.path.join("images", p["image"])
                    if os.path.exists(img):
                        st.image(img, use_container_width=True)
                    st.caption(f"**{p['name']}**")

# ============================= CLUSTERS =============================
elif page == "Clusters IA":
    st.subheader("Clustering automatique par style visuel")
    valid_vecs, valid_pids, valid_rows = [], [], []
    for _, row in products.iterrows():
        pid = str(row["id"])
        if embeddings.get(pid) is not None and os.path.exists(os.path.join("images", row["image"])):
            valid_vecs.append(embeddings[pid])
            valid_pids.append(pid)
            valid_rows.append(row)

    if len(valid_vecs) < 2:
        st.error("Pas assez d’images pour le clustering.")
    else:
        n = min(6, len(valid_vecs))
        kmeans = KMeans(n_clusters=n, n_init="auto", random_state=42)
        kmeans.fit(valid_vecs)
        labels = kmeans.labels_
        pid_to_cluster = {pid: labels[i] for i, pid in enumerate(valid_pids)}
        st.success(f"{n} groupes créés !")

        for c in range(n):
            st.markdown(f"### Cluster {c + 1}")
            cluster = [r for r in valid_rows if pid_to_cluster.get(str(r['id'])) == c]
            cols = st.columns(5)
            for i, r in enumerate(cluster):
                with cols[i % 5]:
                    img = os.path.join("images", r["image"])
                    if os.path.exists(img):
                        st.image(img, use_container_width=True)
                    st.markdown(f"**{r['name']}**")
                    s = get_avg_stars(str(r['id']))
                    l = clicks.get(str(r['id']), 0)
                    st.caption(f"{stars_str(s)} • ❤️ {l} likes")

# ============================= EXPORT PDF & CSV =============================
elif page == "Exporter":
    st.header("Export des données")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Télécharger les avis en PDF")
        if st.button("Générer le PDF", type="primary"):
            pdf_data = generate_pdf()
            b64 = base64.b64encode(pdf_data).decode()
            href = f'<a href="data:application/pdf;base64,{b64}" download="avis_sportshop_{datetime.now().strftime("%Y%m%d")}.pdf">📄 Télécharger le PDF</a>'
            st.markdown(href, unsafe_allow_html=True)
            st.success("PDF généré !")

    with col2:
        st.markdown("### Télécharger en CSV")
        if st.button("Générer le CSV", type="primary"):
            data = []
            for pid, lst in reviews.items():
                for r in lst:
                    p = products[products["id"] == int(pid)].iloc[0]
                    data.append({
                        "Produit": p["name"],
                        "Note": r["stars"],
                        "Commentaire": r["comment"],
                        "Sentiment": sentiment_label(r["comment"]),
                        "Date": datetime.now().strftime("%Y-%m-%d %H:%M")
                    })
            if data:
                df = pd.DataFrame(data)
            else:
                df = pd.DataFrame(columns=["Produit", "Note", "Commentaire", "Sentiment", "Date"])
            csv = df.to_csv(index=False).encode()
            b64 = base64.b64encode(csv).decode()
            href = f'<a href="data:text/csv;base64,{b64}" download="avis_complets.csv">📊 Télécharger le CSV</a>'
            st.markdown(href, unsafe_allow_html=True)
            st.success("CSV généré !")

# ============================= FIN =============================
st.sidebar.markdown("---")
st.sidebar.write("Deep Learning - ECE - Master - 2025")
