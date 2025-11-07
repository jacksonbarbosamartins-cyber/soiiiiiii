import streamlit as st
import pandas as pd
from urllib.parse import quote

st.set_page_config(page_title="Gerador de Mensagens WhatsApp + Vídeo", page_icon="🎥💬", layout="centered")

st.title("🎥💬 Gerador de Mensagens - Reativação com Vídeo")

st.markdown("""
Envie uma planilha com as colunas:
- **nome**
- **telefone** (somente números, exemplo: 5517999999999 ou 17999999999)
- **dias_inativo** (ex: 30, 90, 120, 150)
- **descricao** (opcional)

**OBS:** O mesmo link de vídeo será usado para todos os clientes (campo abaixo).
""")

video_link = st.text_input("🔗 Link do vídeo (mesmo para todos)", value="https://youtu.be/EXEMPLO")

uploaded_file = st.file_uploader("📂 Envie o arquivo Excel ou CSV", type=["xlsx", "csv"])

def gerar_mensagem(nome, dias, descricao, video_link):
    descricao_txt = f" sobre {descricao}" if pd.notna(descricao) and str(descricao).strip() != "" else ""
    try:
        dias = int(dias)
    except:
        dias = 0

    # Prioridade: vídeo para quem já passou 30 dias (30 a 89), depois 90, 120, 150
    if dias >= 30 and dias < 90:
        # mensagem curta com vídeo
        msg = (f"Oi, {nome}! 👋 Faz um tempinho que a gente não se fala. "
               f"Preparei um vídeo rapidinho{descricao_txt} — dá uma olhada: {video_link}\n\n"
               "Quer que eu te mostre opções parecidas?")
        return msg
    elif dias == 90:
        return (f"Oi, {nome}! 👋 Faz 90 dias que a gente não se fala 😅 "
                f"Chegaram umas novidades{descricao_txt} que estão incríveis 😍 "
                "Quer que eu te mostre rapidinho?")
    elif dias == 120:
        return (f"Ei, {nome}! Tudo bem? ☀️ "
                "Tô fazendo um quiz rápido pra saber o que mais combina contigo 😄 "
                "Quer participar e ver novidades?")
    elif dias >= 150:
        return (f"{nome}, tudo bem? 💛 "
                f"Vi que faz um tempinho que não conversamos{descricao_txt}. "
                "Se quiser retomar o papo, estou por aqui 😉")
    else:
        return f"Oi, {nome}! 😊 Tudo certo por aí?"

def make_whatsapp_link(phone, message):
    # normalize phone - remove non-digit chars
    phone_digits = "".join([c for c in str(phone) if c.isdigit()])
    # if phone starts with country code 55 or 0 etc - assume user provides area code or already full number.
    # For safety, do not add extra 55 if number already starts with 55
    if phone_digits.startswith("55"):
        phone_for_link = phone_digits
    elif len(phone_digits) >= 10:
        # assume Brazilian number without country code
        phone_for_link = "55" + phone_digits
    else:
        phone_for_link = phone_digits
    encoded = quote(message)
    return f"https://wa.me/{phone_for_link}?text={encoded}"

if uploaded_file:
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file, dtype=str)
        else:
            df = pd.read_excel(uploaded_file, dtype=str)

        required = {"nome", "telefone", "dias_inativo", "descricao"}
        if required.issubset(set(df.columns)):
            # generate messages and links
            df["mensagem"] = df.apply(lambda x: gerar_mensagem(x["nome"], x["dias_inativo"], x["descricao"], video_link), axis=1)
            df["whatsapp_link"] = df["mensagem"].apply(lambda m: "")  # placeholder
            df["whatsapp_link"] = df.apply(lambda x: make_whatsapp_link(x["telefone"], x["mensagem"]), axis=1)
            st.success("✅ Mensagens geradas com sucesso!")

            for idx, row in df.iterrows():
                with st.expander(f"💬 {row['nome']} ({row['dias_inativo']} dias)"):
                    st.write(row["mensagem"])
                    st.code(row["mensagem"])
                    cols = st.columns([1,1,2])
                    # Open video
                    cols[0].markdown(f"[▶️ Ver vídeo]({video_link})")
                    # WhatsApp link (opens chat with message + video link)
                    cols[1].markdown(f"[💬 Enviar via WhatsApp]({row['whatsapp_link']})")
                    # Text area for quick copy
                    cols[2].text_area("Mensagem (copiar):", value=row["mensagem"], height=120)

            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Baixar todas em CSV", csv, "mensagens_geradas_com_video.csv", "text/csv")
        else:
            st.error("⚠️ A planilha precisa ter as colunas: nome, telefone, dias_inativo e descricao.")
    except Exception as e:
        st.error(f"Erro ao processar arquivo: {e}")

st.markdown("---")
st.caption("💡 Dica: verifique os números no formato correto (somente dígitos). Para envios automáticos em background, peça a versão com scheduler/automation.")
