# kantin_qr_streamlit_camera.py - PAKAI STREAMLIT CAMERA BUILT-IN
import streamlit as st
import cv2
import numpy as np
import zxingcpp
import time
import pandas as pd
import os
import csv
from datetime import datetime
from PIL import Image
import base64
from io import BytesIO
import qrcode

st.set_page_config(
    page_title="Kantin Digital",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============= CSS STYLING =============
st.markdown("""
<style>
    /* Main Header */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 30px;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 10px 20px rgba(0,0,0,0.2);
    }
    
    .main-header h1 {
        font-size: 3rem;
        margin-bottom: 10px;
        font-weight: bold;
    }
    
    .main-header p {
        font-size: 1.2rem;
        opacity: 0.9;
    }
    
    /* Cards */
    .card {
        background: white;
        border-radius: 15px;
        padding: 25px;
        margin-bottom: 25px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        border: 1px solid #e0e0e0;
    }
    
    .scan-card {
        border-top: 5px solid #3498db;
    }
    
    .product-card {
        border-top: 5px solid #2ecc71;
    }
    
    .crud-card {
        border-top: 5px solid #f39c12;
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 10px;
        padding: 12px 24px;
        font-weight: bold;
        transition: all 0.3s;
        border: none;
    }
    
    .btn-primary {
        background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
        color: white;
    }
    
    .btn-success {
        background: linear-gradient(135deg, #2ecc71 0%, #27ae60 100%);
        color: white;
    }
    
    .btn-warning {
        background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%);
        color: white;
    }
    
    .btn-danger {
        background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
        color: white;
    }
    
    /* Status Indicators */
    .status-success {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        border: 2px solid #28a745;
        color: #155724;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
    }
    
    .status-error {
        background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
        border: 2px solid #dc3545;
        color: #721c24;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
    }
    
    .status-info {
        background: linear-gradient(135deg, #d1ecf1 0%, #bee5eb 100%);
        border: 2px solid #17a2b8;
        color: #0c5460;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
    }
    
    /* Tables */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
    }
    
    /* Scanner Frame */
    .scanner-frame {
        border: 3px solid #3498db;
        border-radius: 15px;
        padding: 10px;
        background: #2c3e50;
        margin: 20px 0;
    }
    
    /* QR Code Display */
    .qrcode-result {
        background: #f8f9fa;
        border: 2px solid #6c757d;
        border-radius: 10px;
        padding: 20px;
        font-family: 'Courier New', monospace;
        font-size: 24px;
        font-weight: bold;
        text-align: center;
        letter-spacing: 2px;
        margin: 20px 0;
    }
    
    /* Price Tag */
    .price-tag {
        background: linear-gradient(135deg, #ffd700 0%, #ffa500 100%);
        border-radius: 50px;
        padding: 15px 30px;
        display: inline-block;
        font-weight: bold;
        color: #000;
        font-size: 1.5rem;
        box-shadow: 0 5px 15px rgba(255, 165, 0, 0.3);
    }
    
    /* QR Code Image */
    .qrcode-img {
        border: 3px solid #3498db;
        border-radius: 10px;
        padding: 10px;
        background: white;
        margin: 10px auto;
        display: block;
        max-width: 200px;
    }
</style>
""", unsafe_allow_html=True)

# ============= FUNGSI UTAMA =============
class KantinDigital:
    def __init__(self):
        self.csv_file = "produk_kantin.csv"
        self.initialize_csv()
        self.products = self.load_products()
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'scanned_qrcode' not in st.session_state:
            st.session_state.scanned_qrcode = None
        if 'scan_image' not in st.session_state:
            st.session_state.scan_image = None
        if 'cart' not in st.session_state:
            st.session_state.cart = []
        if 'transaction_history' not in st.session_state:
            st.session_state.transaction_history = []
        if 'edit_mode' not in st.session_state:
            st.session_state.edit_mode = False
        if 'edit_product_id' not in st.session_state:
            st.session_state.edit_product_id = None
        if 'show_camera' not in st.session_state:
            st.session_state.show_camera = False
    
    def initialize_csv(self):
        """Initialize CSV file with sample data if not exists"""
        if not os.path.exists(self.csv_file):
            sample_data = [
                {'qrcode': 'NASIGORENG', 'nama': 'NASI GORENG', 'harga': 12000, 'stok': 50, 'kategori': 'Makanan'},
                {'qrcode': 'MIEGORENG', 'nama': 'MIE GORENG', 'harga': 11000, 'stok': 40, 'kategori': 'Makanan'},
                {'qrcode': 'ESTEH', 'nama': 'ES TEH', 'harga': 3000, 'stok': 100, 'kategori': 'Minuman'},
                {'qrcode': 'AYAMGORENG', 'nama': 'AYAM GORENG', 'harga': 15000, 'stok': 30, 'kategori': 'Makanan'},
                {'qrcode': 'KOPI', 'nama': 'KOPI', 'harga': 5000, 'stok': 80, 'kategori': 'Minuman'},
            ]
            
            df = pd.DataFrame(sample_data)
            df.to_csv(self.csv_file, index=False)
    
    def load_products(self):
        """Load products from CSV"""
        try:
            df = pd.read_csv(self.csv_file)
            products = {}
            for _, row in df.iterrows():
                products[str(row['qrcode'])] = {
                    'nama': row['nama'],
                    'harga': int(row['harga']),
                    'stok': int(row['stok']),
                    'kategori': row['kategori']
                }
            return products
        except:
            return {}
    
    def save_products(self):
        """Save products to CSV"""
        try:
            data = []
            for qrcode, product in self.products.items():
                data.append({
                    'qrcode': qrcode,
                    'nama': product['nama'],
                    'harga': product['harga'],
                    'stok': product['stok'],
                    'kategori': product['kategori']
                })
            
            df = pd.DataFrame(data)
            df.to_csv(self.csv_file, index=False)
            return True
        except Exception as e:
            st.error(f"Error saving products: {e}")
            return False
    
    def generate_qr_code(self, qrcode_text):
        """Generate QR Code image"""
        try:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(qrcode_text)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            return np.array(img.convert('RGB'))
        except:
            # Fallback
            img = Image.new('RGB', (200, 200), color='white')
            draw = ImageDraw.Draw(img)
            draw.text((50, 80), qrcode_text, fill="black")
            return np.array(img)
    
    def scan_qrcode_with_streamlit_camera(self):
        """Scan QR Code using Streamlit's built-in camera"""
        st.markdown('<div class="card scan-card">', unsafe_allow_html=True)
        st.markdown("<h3>📱 SCAN QR CODE</h3>", unsafe_allow_html=True)
        
        # Cara 1: Pakai camera_input Streamlit (paling mudah)
        st.markdown("### 📸 AMBIL FOTO QR CODE")
        
        # Ambil foto dengan camera
        camera_photo = st.camera_input(
            "Arahkan kamera ke QR Code dan ambil foto",
            key="qr_camera"
        )
        
        if camera_photo is not None:
            # Convert ke image
            image = Image.open(camera_photo)
            image_np = np.array(image)
            
            # Convert ke BGR untuk OpenCV
            if len(image_np.shape) == 3:
                if image_np.shape[2] == 4:  # RGBA
                    image_np = cv2.cvtColor(image_np, cv2.COLOR_RGBA2BGR)
                else:  # RGB
                    image_np = cv2.cvtColor(image_np, cv2.COLOR_RGB2BGR)
            
            # Tampilkan gambar yang diambil
            st.image(image, caption="Foto yang diambil", use_container_width=True)
            
            # Coba scan QR Code
            try:
                results = zxingcpp.read_barcodes(image_np)
                
                if results:
                    qrcode_data = results[0].text
                    
                    # Simpan hasil scan
                    st.session_state.scanned_qrcode = qrcode_data
                    st.session_state.scan_image = image_np
                    
                    st.success(f"✅ QR Code ditemukan: **{qrcode_data}**")
                    st.balloons()
                    
                    # Redirect otomatis setelah 2 detik
                    time.sleep(2)
                    st.rerun()
                else:
                    st.error("❌ Tidak ada QR Code terdeteksi dalam foto")
                    st.info("Coba lagi dengan foto yang lebih jelas")
            except Exception as e:
                st.error(f"❌ Error scanning: {e}")
        
        # Cara 2: Upload gambar
        st.markdown("---")
        st.markdown("### 📁 ATAU UPLOAD GAMBAR QR CODE")
        
        uploaded_file = st.file_uploader(
            "Upload gambar QR Code",
            type=['png', 'jpg', 'jpeg'],
            key="qr_upload"
        )
        
        if uploaded_file is not None:
            # Baca gambar
            image = Image.open(uploaded_file)
            image_np = np.array(image)
            
            # Convert ke BGR untuk OpenCV
            if len(image_np.shape) == 3:
                if image_np.shape[2] == 4:  # RGBA
                    image_np = cv2.cvtColor(image_np, cv2.COLOR_RGBA2BGR)
                else:  # RGB
                    image_np = cv2.cvtColor(image_np, cv2.COLOR_RGB2BGR)
            
            # Tampilkan gambar
            st.image(image, caption="Gambar yang diupload", use_container_width=True)
            
            # Coba scan QR Code
            try:
                results = zxingcpp.read_barcodes(image_np)
                
                if results:
                    qrcode_data = results[0].text
                    
                    # Simpan hasil scan
                    st.session_state.scanned_qrcode = qrcode_data
                    st.session_state.scan_image = image_np
                    
                    st.success(f"✅ QR Code ditemukan: **{qrcode_data}**")
                    st.balloons()
                    
                    # Redirect otomatis
                    time.sleep(2)
                    st.rerun()
                else:
                    st.error("❌ Tidak ada QR Code terdeteksi")
            except Exception as e:
                st.error(f"❌ Error scanning: {e}")
        
        # QR Code Generator untuk testing
        st.markdown("---")
        with st.expander("🔄 BUAT QR CODE UNTUK TESTING"):
            st.markdown("### Generate QR Code Test")
            
            col1, col2 = st.columns(2)
            with col1:
                test_qrcode = st.text_input("Kode QR:", value="NASIGORENG")
                test_name = st.text_input("Nama Produk:", value="NASI GORENG")
            
            with col2:
                if st.button("🖨️ GENERATE QR"):
                    qr_img = self.generate_qr_code(test_qrcode)
                    st.image(qr_img, caption=f"QR Code: {test_qrcode}", width=200)
                    st.success(f"QR Code '{test_qrcode}' berhasil dibuat!")
                    
                    # Tampilkan cara pakai
                    st.info("""
                    **Cara test:**
                    1. Tampilkan QR Code ini di layar HP/laptop lain
                    2. Ambil foto dengan kamera di atas
                    3. QR Code akan terbaca
                    """)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def display_scanned_product(self):
        """Display scanned product information"""
        if st.session_state.scanned_qrcode:
            qrcode = st.session_state.scanned_qrcode
            
            st.markdown('<div class="card product-card">', unsafe_allow_html=True)
            st.markdown("<h3>📋 PRODUK DITEMUKAN</h3>", unsafe_allow_html=True)
            
            if qrcode in self.products:
                product = self.products[qrcode]
                
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    if st.session_state.scan_image is not None:
                        # Convert BGR ke RGB untuk display
                        scan_img_rgb = cv2.cvtColor(st.session_state.scan_image, cv2.COLOR_BGR2RGB)
                        st.image(scan_img_rgb, caption="Hasil Scanning", use_container_width=True)
                    else:
                        # Generate QR Code untuk ditampilkan
                        qr_img = self.generate_qr_code(qrcode)
                        st.image(qr_img, caption=f"QR Code: {qrcode}", use_container_width=True)
                
                with col2:
                    st.markdown(f'''
                    <div style="padding: 20px;">
                        <h2>{product['nama']}</h2>
                        <p><strong>📊 QR Code:</strong> <code>{qrcode}</code></p>
                        <p><strong>🏷️ Kategori:</strong> {product['kategori']}</p>
                        <p><strong>📦 Stok Tersedia:</strong> {product['stok']} unit</p>
                        <div class="price-tag">
                            Rp {product['harga']:,}
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
                
                # Quantity selection
                col1, col2 = st.columns([1, 1])
                with col1:
                    max_qty = min(product['stok'], 10) if product['stok'] > 0 else 0
                    qty = st.number_input(
                        "Jumlah:",
                        min_value=1,
                        max_value=max_qty,
                        value=1,
                        key="product_qty"
                    )
                
                with col2:
                    total = qty * product['harga']
                    st.markdown(f'''
                    <div style="background: #f8f9fa; padding: 20px; border-radius: 10px;">
                        <h4>Total Bayar:</h4>
                        <h2 style="color: #e74c3c;">Rp {total:,}</h2>
                    </div>
                    ''', unsafe_allow_html=True)
                
                # Action buttons
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("🛒 TAMBAH KE KERANJANG", use_container_width=True, type="primary"):
                        item = {
                            'qrcode': qrcode,
                            'nama': product['nama'],
                            'harga': product['harga'],
                            'qty': qty,
                            'total': total
                        }
                        st.session_state.cart.append(item)
                        st.success(f"✅ {qty} {product['nama']} ditambahkan ke keranjang!")
                        time.sleep(1)
                        st.rerun()
                
                with col2:
                    if st.button("📝 EDIT PRODUK", use_container_width=True, type="secondary"):
                        st.session_state.edit_mode = True
                        st.session_state.edit_product_id = qrcode
                        st.rerun()
                
                with col3:
                    if st.button("🖨️ CETAK QR", use_container_width=True, type="secondary"):
                        qr_img = self.generate_qr_code(qrcode)
                        st.image(qr_img, caption=f"QR Code untuk {product['nama']}", use_container_width=True)
                        st.success(f"QR Code {qrcode} siap dicetak!")
            
            else:
                st.markdown(f'''
                <div class="status-info">
                    <h4>⚠️ PRODUK BARU</h4>
                    <p>QR Code <strong>{qrcode}</strong> belum terdaftar.</p>
                    <p>Silakan tambahkan produk baru:</p>
                </div>
                ''', unsafe_allow_html=True)
                
                self.add_product_form(qrcode)
            
            # Tombol scan lagi
            if st.button("🔍 SCAN LAGI", use_container_width=True):
                st.session_state.scanned_qrcode = None
                st.session_state.scan_image = None
                st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    def add_product_form(self, qrcode=None):
        """Form untuk menambah produk baru"""
        with st.form(key="add_product_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                new_qrcode = st.text_input(
                    "QR Code Produk:",
                    value=qrcode if qrcode else "",
                    key="new_qrcode"
                )
                new_name = st.text_input("Nama Produk:", key="new_name")
                new_category = st.selectbox(
                    "Kategori:",
                    ["Makanan", "Minuman", "Snack", "Lainnya"],
                    key="new_category"
                )
            
            with col2:
                new_price = st.number_input(
                    "Harga (Rp):",
                    min_value=1000,
                    max_value=1000000,
                    value=10000,
                    step=1000,
                    key="new_price"
                )
                new_stock = st.number_input(
                    "Stok Awal:",
                    min_value=1,
                    max_value=1000,
                    value=10,
                    key="new_stock"
                )
            
            submit = st.form_submit_button("💾 SIMPAN PRODUK", use_container_width=True)
            
            if submit:
                if new_qrcode and new_name:
                    self.products[new_qrcode] = {
                        'nama': new_name.upper(),
                        'harga': new_price,
                        'stok': new_stock,
                        'kategori': new_category
                    }
                    
                    if self.save_products():
                        st.success(f"✅ Produk '{new_name}' berhasil disimpan!")
                        time.sleep(1)
                        st.rerun()
                else:
                    st.error("❌ Harap isi semua field yang diperlukan!")
    
    def crud_operations(self):
        """CRUD Operations Interface"""
        st.markdown('<div class="card crud-card">', unsafe_allow_html=True)
        st.markdown("<h3>📝 MANAJEMEN PRODUK</h3>", unsafe_allow_html=True)
        
        # Tabs untuk CRUD operations
        tab1, tab2, tab3 = st.tabs(["📋 Daftar Produk", "➕ Tambah Produk", "✏️ Edit/Hapus"])
        
        with tab1:
            self.display_products_table()
        
        with tab2:
            st.markdown("### TAMBAH PRODUK BARU")
            self.add_product_form()
        
        with tab3:
            self.edit_delete_products()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def display_products_table(self):
        """Display products in a table"""
        if self.products:
            data = []
            for qrcode, product in self.products.items():
                data.append({
                    'QR Code': qrcode,
                    'Nama Produk': product['nama'],
                    'Kategori': product['kategori'],
                    'Harga': f"Rp {product['harga']:,}",
                    'Stok': product['stok']
                })
            
            df = pd.DataFrame(data)
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Stok": st.column_config.ProgressColumn(
                        "Stok",
                        help="Jumlah stok tersedia",
                        format="%d",
                        min_value=0,
                        max_value=100
                    )
                }
            )
            
            # Statistics
            col1, col2, col3, col4 = st.columns(4)
            total_products = len(self.products)
            total_stock = sum(p['stok'] for p in self.products.values())
            total_value = sum(p['harga'] * p['stok'] for p in self.products.values())
            avg_price = sum(p['harga'] for p in self.products.values()) / total_products if total_products > 0 else 0
            
            with col1:
                st.metric("Total Produk", total_products)
            with col2:
                st.metric("Total Stok", total_stock)
            with col3:
                st.metric("Nilai Inventori", f"Rp {total_value:,}")
            with col4:
                st.metric("Rata-rata Harga", f"Rp {avg_price:,.0f}")
        else:
            st.info("📭 Belum ada produk yang terdaftar.")
    
    def edit_delete_products(self):
        """Edit and delete products"""
        if self.products:
            # Select product to edit
            product_options = [f"{qrcode} - {product['nama']}" 
                             for qrcode, product in self.products.items()]
            
            selected = st.selectbox(
                "Pilih Produk untuk Edit/Hapus:",
                options=product_options,
                key="edit_select"
            )
            
            if selected:
                selected_qrcode = selected.split(" - ")[0]
                product = self.products[selected_qrcode]
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("### 📝 EDIT PRODUK")
                    
                    with st.form(key="edit_product_form"):
                        edit_name = st.text_input("Nama Produk:", value=product['nama'])
                        edit_category = st.selectbox(
                            "Kategori:",
                            ["Makanan", "Minuman", "Snack", "Lainnya"],
                            index=["Makanan", "Minuman", "Snack", "Lainnya"].index(product['kategori'])
                        )
                        edit_price = st.number_input(
                            "Harga (Rp):",
                            min_value=1000,
                            max_value=1000000,
                            value=product['harga']
                        )
                        edit_stock = st.number_input(
                            "Stok:",
                            min_value=0,
                            max_value=1000,
                            value=product['stok']
                        )
                        
                        edit_submit = st.form_submit_button("💾 UPDATE PRODUK", use_container_width=True)
                        
                        if edit_submit:
                            self.products[selected_qrcode] = {
                                'nama': edit_name.upper(),
                                'harga': edit_price,
                                'stok': edit_stock,
                                'kategori': edit_category
                            }
                            
                            if self.save_products():
                                st.success("✅ Produk berhasil diupdate!")
                                time.sleep(1)
                                st.rerun()
                
                with col2:
                    st.markdown("### 🗑️ HAPUS PRODUK")
                    st.markdown(f'''
                    <div class="status-error">
                        <h4>⚠️ PERINGATAN!</h4>
                        <p>Anda akan menghapus produk:</p>
                        <h3>{product['nama']}</h3>
                        <p>QR Code: <strong>{selected_qrcode}</strong></p>
                        <p>Harga: Rp {product['harga']:,}</p>
                        <p>Stok: {product['stok']} unit</p>
                    </div>
                    ''', unsafe_allow_html=True)
                    
                    if st.button("🗑️ HAPUS PRODUK INI", use_container_width=True, type="primary"):
                        if st.checkbox("Saya yakin ingin menghapus produk ini"):
                            del self.products[selected_qrcode]
                            if self.save_products():
                                st.success("✅ Produk berhasil dihapus!")
                                time.sleep(1)
                                st.rerun()
        else:
            st.info("📭 Belum ada produk yang terdaftar.")
    
    def shopping_cart(self):
        """Display shopping cart"""
        if st.session_state.cart:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("<h3>🛒 KERANJANG BELANJA</h3>", unsafe_allow_html=True)
            
            total_items = sum(item['qty'] for item in st.session_state.cart)
            total_amount = sum(item['total'] for item in st.session_state.cart)
            
            # Display cart items
            for i, item in enumerate(st.session_state.cart):
                col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 2, 1])
                
                with col1:
                    st.write(f"**{item['nama']}**")
                    st.write(f"QR Code: {item['qrcode']}")
                
                with col2:
                    st.write(f"Harga: Rp {item['harga']:,}")
                
                with col3:
                    st.write(f"Jumlah: {item['qty']}")
                
                with col4:
                    st.write(f"Subtotal: Rp {item['total']:,}")
                
                with col5:
                    if st.button("🗑️", key=f"remove_{i}"):
                        st.session_state.cart.pop(i)
                        st.rerun()
            
            st.markdown("---")
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f'''
                <div style="background: #f8f9fa; padding: 20px; border-radius: 10px;">
                    <h4>Ringkasan Belanja:</h4>
                    <p>Total Item: <strong>{total_items}</strong></p>
                    <p>Total Belanja: <strong>Rp {total_amount:,}</strong></p>
                </div>
                ''', unsafe_allow_html=True)
            
            with col2:
                if st.button("💰 PROSES PEMBAYARAN", use_container_width=True, type="primary"):
                    self.process_payment(total_amount)
            
            if st.button("🧹 KOSONGKAN KERANJANG", use_container_width=True, type="secondary"):
                st.session_state.cart = []
                st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    def process_payment(self, total_amount):
        """Process payment transaction"""
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("<h3>💰 PROSES PEMBAYARAN</h3>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            payment_method = st.selectbox(
                "Metode Pembayaran:",
                ["Tunai", "QRIS", "Debit Card", "E-Wallet"]
            )
            
            amount_paid = st.number_input(
                "Jumlah Bayar (Rp):",
                min_value=total_amount,
                max_value=total_amount * 10,
                value=total_amount,
                step=1000
            )
            
            if amount_paid >= total_amount:
                change = amount_paid - total_amount
                
                if st.button("✅ KONFIRMASI PEMBAYARAN", use_container_width=True, type="primary"):
                    # Update stock
                    for item in st.session_state.cart:
                        if item['qrcode'] in self.products:
                            self.products[item['qrcode']]['stok'] -= item['qty']
                    
                    # Save updated products
                    self.save_products()
                    
                    # Record transaction
                    transaction = {
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        'items': st.session_state.cart.copy(),
                        'total': total_amount,
                        'payment_method': payment_method,
                        'amount_paid': amount_paid,
                        'change': change
                    }
                    
                    st.session_state.transaction_history.append(transaction)
                    st.session_state.cart = []
                    
                    # Show receipt
                    st.markdown(f'''
                    <div class="status-success">
                        <h3>✅ TRANSAKSI BERHASIL!</h3>
                        <p>Tanggal: {transaction['timestamp']}</p>
                        <p>Metode Bayar: {payment_method}</p>
                        <p>Total: Rp {total_amount:,}</p>
                        <p>Bayar: Rp {amount_paid:,}</p>
                        <p>Kembali: Rp {change:,}</p>
                    </div>
                    ''', unsafe_allow_html=True)
                    
                    st.balloons()
                    time.sleep(3)
                    st.rerun()
        
        with col2:
            st.markdown(f'''
            <div style="background: linear-gradient(135deg, #2ecc71 0%, #27ae60 100%); 
                      padding: 30px; border-radius: 15px; color: white; text-align: center;">
                <h2>TOTAL TAGIHAN</h2>
                <h1 style="font-size: 3rem;">Rp {total_amount:,}</h1>
                <p>Total {len(st.session_state.cart)} item</p>
            </div>
            ''', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def display_transaction_history(self):
        """Display transaction history"""
        if st.session_state.transaction_history:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("<h3>📊 RIWAYAT TRANSAKSI</h3>", unsafe_allow_html=True)
            
            for i, transaction in enumerate(reversed(st.session_state.transaction_history[-5:])):
                with st.expander(f"Transaksi {i+1} - {transaction['timestamp']}"):
                    st.write(f"**Total:** Rp {transaction['total']:,}")
                    st.write(f"**Metode Bayar:** {transaction['payment_method']}")
                    st.write(f"**Bayar:** Rp {transaction['amount_paid']:,}")
                    st.write(f"**Kembali:** Rp {transaction['change']:,}")
                    
                    for item in transaction['items']:
                        st.write(f"- {item['qty']}x {item['nama']}: Rp {item['total']:,}")
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    def run(self):
        """Main application runner"""
        # Main Header
        st.markdown('<div class="main-header">', unsafe_allow_html=True)
        st.markdown('<h1>🏪 KANTIN DIGITAL - QR CODE</h1>', unsafe_allow_html=True)
        st.markdown('<p>Scan QR Code • Transaksi • Manajemen Produk</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Main layout
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Scanner Section
            self.scan_qrcode_with_streamlit_camera()
            
            # Display scanned product
            if st.session_state.scanned_qrcode:
                self.display_scanned_product()
            
            # Shopping Cart
            self.shopping_cart()
            
            # Transaction History
            self.display_transaction_history()
        
        with col2:
            # Sidebar - CRUD Operations
            self.crud_operations()
            
            # Quick Actions
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("<h4>⚡ AKSI CEPAT</h4>", unsafe_allow_html=True)
            
            if st.button("🔄 REFRESH DATA", use_container_width=True):
                self.products = self.load_products()
                st.success("✅ Data diperbarui!")
                st.rerun()
            
            if st.button("📥 EXPORT CSV", use_container_width=True):
                self.save_products()
                with open(self.csv_file, "rb") as f:
                    st.download_button(
                        label="📥 UNDUH FILE CSV",
                        data=f,
                        file_name="produk_kantin.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
            
            if st.button("📊 STATISTIK", use_container_width=True):
                st.session_state.show_stats = not st.session_state.get('show_stats', False)
                st.rerun()
            
            if st.session_state.get('show_stats', False):
                st.markdown("---")
                st.markdown("### 📈 STATISTIK")
                
                total_products = len(self.products)
                total_stock = sum(p['stok'] for p in self.products.values())
                total_value = sum(p['harga'] * p['stok'] for p in self.products.values())
                
                st.metric("Total Produk", total_products)
                st.metric("Total Stok", total_stock)
                st.metric("Nilai Inventori", f"Rp {total_value:,}")
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Manual QR Code Input
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("<h4>🔢 INPUT MANUAL</h4>", unsafe_allow_html=True)
            
            manual_qrcode = st.text_input("Masukkan QR Code:", key="manual_qrcode")
            
            if st.button("🔍 CARI PRODUK", use_container_width=True):
                if manual_qrcode:
                    st.session_state.scanned_qrcode = manual_qrcode
                    st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)

# ============= RUN APPLICATION =============
if __name__ == "__main__":
    # Install: pip install streamlit opencv-python numpy pandas pillow qrcode[pil] zxing-cpp
    from PIL import ImageDraw  # Import tambahan
    
    app = KantinDigital()
    app.run()