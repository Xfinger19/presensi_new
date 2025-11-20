class PresensiApp {
    constructor() {
        this.init();
    }
    
    init() {
        this.loadPresensi();
        this.loadStats();
        this.attachEventListeners();
    }
    
    attachEventListeners() {
        document.getElementById('presensiForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.simpanPresensi();
        });
        
        document.getElementById('refreshBtn').addEventListener('click', () => {
            this.loadPresensi();
            this.loadStats();
        });
    }
    
    async simpanPresensi() {
        const formData = {
            nama: document.getElementById('nama').value,
            keterangan: document.getElementById('keterangan').value
        };
        
        try {
            const response = await fetch('/presensi', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });
            
            const result = await response.json();
            
            if (response.ok) {
                alert('Presensi berhasil disimpan!');
                document.getElementById('presensiForm').reset();
                this.loadPresensi();
                this.loadStats();
            } else {
                alert('Error: ' + result.error);
            }
        } catch (error) {
            alert('Terjadi kesalahan: ' + error.message);
        }
    }
    
    async loadPresensi() {
        this.showLoading(true);
        
        try {
            const response = await fetch('/presensi');
            const data = await response.json();
            
            if (response.ok) {
                this.renderPresensi(data);
            } else {
                console.error('Error loading data:', data.error);
                document.getElementById('presensiList').innerHTML = '<div class="no-data">Error loading data</div>';
            }
        } catch (error) {
            console.error('Error loading data:', error);
            document.getElementById('presensiList').innerHTML = '<div class="no-data">Error loading data</div>';
        } finally {
            this.showLoading(false);
        }
    }
    
    async loadStats() {
        try {
            const response = await fetch('/stats');
            const data = await response.json();
            
            if (response.ok) {
                document.getElementById('totalPresensi').textContent = data.total;
                document.getElementById('totalHadir').textContent = data.hadir;
            }
        } catch (error) {
            console.error('Error loading stats:', error);
        }
    }
    
    renderPresensi(data) {
        const container = document.getElementById('presensiList');
        
        if (data.length === 0) {
            container.innerHTML = '<div class="no-data">Belum ada data presensi</div>';
            return;
        }
        
        container.innerHTML = data.map(item => `
            <div class="presensi-item">
                <div class="presensi-info">
                    <h4>${item.nama}</h4>
                    <div class="presensi-meta">
                        <span><i class="far fa-clock"></i> ${item.waktu}</span>
                        <span class="keterangan-badge keterangan-${item.keterangan.toLowerCase()}">
                            ${item.keterangan}
                        </span>
                    </div>
                </div>
                <button class="delete-btn" onclick="app.hapusPresensi(${item.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        `).join('');
    }
    
    async hapusPresensi(id) {
        if (!confirm('Apakah Anda yakin ingin menghapus data ini?')) {
            return;
        }
        
        try {
            const response = await fetch(`/hapus/${id}`, {
                method: 'DELETE'
            });
            
            const result = await response.json();
            
            if (response.ok) {
                this.loadPresensi();
                this.loadStats();
            } else {
                alert('Gagal menghapus data: ' + result.error);
            }
        } catch (error) {
            alert('Terjadi kesalahan: ' + error.message);
        }
    }
    
    showLoading(show) {
        document.getElementById('loading').style.display = show ? 'block' : 'none';
    }
}

// Inisialisasi aplikasi
const app = new PresensiApp();