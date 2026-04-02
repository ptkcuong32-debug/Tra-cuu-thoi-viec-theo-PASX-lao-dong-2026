import streamlit as st
import pandas as pd
from datetime import datetime
from dateutil.relativedelta import relativedelta

# --- HÀM TÍNH TOÁN ---
def tinh_ngay_nghi_huu(ngay_sinh, gioi_tinh, du_15_nam_nndh):
    if pd.isnull(ngay_sinh): return pd.NaT
    if gioi_tinh == 'Nam':
        if ngay_sinh < datetime(1961, 1, 1).date():
            tuoi_huu_nam, tuoi_huu_thang = 60, 0
        else:
            thang_cong_them = (ngay_sinh.year - 1960) * 3
            tuoi_huu_nam = 60 + (thang_cong_them // 12)
            tuoi_huu_thang = thang_cong_them % 12
            if tuoi_huu_nam >= 62:
                tuoi_huu_nam, tuoi_huu_thang = 62, 0
    else: # Nữ
        if ngay_sinh < datetime(1966, 1, 1).date():
            tuoi_huu_nam, tuoi_huu_thang = 55, 0
        else:
            thang_cong_them = (ngay_sinh.year - 1965) * 4
            tuoi_huu_nam = 55 + (thang_cong_them // 12)
            tuoi_huu_thang = thang_cong_them % 12
            if tuoi_huu_nam >= 60:
                tuoi_huu_nam, tuoi_huu_thang = 60, 0
                
    if du_15_nam_nndh == 'Có':
        tuoi_huu_nam -= 5
        
    return ngay_sinh + relativedelta(years=tuoi_huu_nam, months=tuoi_huu_thang)

def tinh_thoi_gian_lam_viec(ngay_bat_dau, ngay_ket_thuc):
    if pd.isnull(ngay_bat_dau) or pd.isnull(ngay_ket_thuc): return 0
    delta = relativedelta(ngay_ket_thuc, ngay_bat_dau)
    return delta.years * 12 + delta.months

# --- GIAO DIỆN WEB ---
st.set_page_config(page_title="Tra cứu điều kiện thôi việc", page_icon="🏢")
st.title("Tra cứu điều kiện hỗ trợ thôi việc 2026")
st.write("Vui lòng nhập thông tin cá nhân để tự kiểm tra điều kiện hưởng trợ cấp theo văn bản 10521/VNPT-NL.")

with st.form("form_tra_cuu"):
    col1, col2 = st.columns(2)
    with col1:
        ngay_sinh = st.date_input("1. Ngày tháng năm sinh", min_value=datetime(1950, 1, 1).date(), value=datetime(1980, 1, 1).date())
        gioi_tinh = st.selectbox("2. Giới tính", ["Nam", "Nữ"])
        trinh_do = st.selectbox("3. Trình độ chuyên môn", ["Từ Đại học trở lên", "Dưới Đại học"])
        
    with col2:
        ngay_bat_dau = st.date_input("4. Ngày bắt đầu làm việc", value=datetime(2010, 1, 1).date())
        ngay_ket_thuc = st.date_input("5. Ngày dự kiến xin thôi việc", value=datetime(2026, 1, 1).date())
        nndh = st.checkbox("Có đủ 15 năm làm công việc Nặng nhọc, Độc hại")
        suc_khoe = st.checkbox("Sức khỏe hạn chế / Không đáp ứng yêu cầu công việc")

    nguyen_vong = st.checkbox("Tôi tự nguyện có nguyện vọng xin thôi việc")
    
    submitted = st.form_submit_button("Kiểm tra kết quả")

# --- XỬ LÝ KHI BẤM NÚT ---
if submitted:
    is_dh = 1 if trinh_do == "Từ Đại học trở lên" else 2
    is_nndh = "Có" if nndh else "Không"
    is_sk = "C" if suc_khoe else "K"
    is_nv = "C" if nguyen_vong else "K"
    
    ngay_huu = tinh_ngay_nghi_huu(ngay_sinh, gioi_tinh, is_nndh)
    so_thang_den_huu = tinh_thoi_gian_lam_viec(ngay_ket_thuc, ngay_huu) if ngay_huu > ngay_ket_thuc else 0
    tuoi_hien_tai = relativedelta(ngay_ket_thuc, ngay_sinh).years
    
    dieu_kien_dh = (is_dh == 1) and (tuoi_hien_tai >= 45) and (is_sk == "C")
    dieu_kien_duoi_dh = (is_dh == 2)
    
    du_dieu_kien = (is_nv == "C") and (so_thang_den_huu >= 24) and (dieu_kien_dh or dieu_kien_duoi_dh)
    
    thang_lam_viec = tinh_thoi_gian_lam_viec(ngay_bat_dau, ngay_ket_thuc)
    nam_tinh_ho_tro = (thang_lam_viec // 12) + (0 if (thang_lam_viec % 12) == 0 else (0.5 if (thang_lam_viec % 12) <= 6 else 1))
    tien_ho_tro = nam_tinh_ho_tro * 4000000 if du_dieu_kien else 0
    
    st.markdown("---")
    st.subheader("KẾT QUẢ KIỂM TRA")
    st.write(f"**Ngày nghỉ hưu dự kiến của bạn:** {ngay_huu.strftime('%d/%m/%Y')}")
    st.write(f"**Thời gian còn lại đến hưu (tính từ ngày thôi việc):** {so_thang_den_huu} tháng")
    st.write(f"**Thời gian làm việc:** {thang_lam_viec} tháng (Quy đổi tính hỗ trợ: {nam_tinh_ho_tro} năm)")
    
    if du_dieu_kien:
        st.success("✅ BẠN ĐỦ ĐIỀU KIỆN hưởng chính sách hỗ trợ thôi việc từ Tập đoàn.")
        st.info(f"💰 Mức tiền hỗ trợ thôi việc dự kiến: **{tien_ho_tro:,.0f} VNĐ** (Mức này chưa bao gồm trợ cấp thôi việc nửa tháng lương mỗi năm theo quy định của nhà nước).")
    else:
        st.error("❌ BẠN CHƯA ĐỦ ĐIỀU KIỆN hưởng chính sách hỗ trợ của Tập đoàn.")
        if so_thang_den_huu < 24:
            st.warning("Lý do: Thời gian làm việc còn lại đến tuổi nghỉ hưu của bạn dưới 24 tháng.")
        elif is_nv == "K":
            st.warning("Lý do: Bạn chưa đánh dấu vào ô 'Tự nguyện có nguyện vọng xin thôi việc'.")
