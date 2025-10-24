// API Base URL
const API_BASE = 'http://localhost:8000';

// Elements
const uploadArea = document.getElementById('uploadArea');
const pdfInput = document.getElementById('pdfInput');
const uploadStatus = document.getElementById('uploadStatus');
const queryInput = document.getElementById('queryInput');
const submitQuery = document.getElementById('submitQuery');
const resultsSection = document.getElementById('resultsSection');
const loadingOverlay = document.getElementById('loadingOverlay');
const explanation = document.getElementById('explanation');
const techList = document.getElementById('techList');

let network = null;

// Upload Area Click
uploadArea.addEventListener('click', () => {
    pdfInput.click();
});

// Drag and Drop
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    
    const files = e.dataTransfer.files;
    if (files.length > 0 && files[0].type === 'application/pdf') {
        pdfInput.files = files;
        uploadPDF(files[0]);
    }
});

// File Input Change
pdfInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        uploadPDF(e.target.files[0]);
    }
});

// Upload PDF
async function uploadPDF(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    showLoading(true);
    
    try {
        const response = await fetch(`${API_BASE}/upload-pdf`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showStatus('success', `✅ PDF başarıyla yüklendi! ${data.chunks_count} chunk oluşturuldu.`);
        } else {
            showStatus('error', `❌ Hata: ${data.detail}`);
        }
    } catch (error) {
        showStatus('error', `❌ Yükleme hatası: ${error.message}`);
    } finally {
        showLoading(false);
    }
}

// Submit Query
submitQuery.addEventListener('click', async () => {
    const query = queryInput.value.trim();
    
    if (!query) {
        alert('Lütfen projenizi tanımlayın!');
        return;
    }
    
    showLoading(true);
    
    try {
        const response = await fetch(`${API_BASE}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayResults(data);
        } else {
            alert(`Hata: ${data.detail}`);
        }
    } catch (error) {
        alert(`Sorgu hatası: ${error.message}`);
    } finally {
        showLoading(false);
    }
});

// Display Results
function displayResults(data) {
    // Show results section
    resultsSection.style.display = 'block';
    
    // Display explanation
    explanation.innerHTML = `<p>${data.explanation}</p>`;
    
    // Draw diagram
    drawDiagram(data.diagram_data);
    
    // Display technologies
    displayTechnologies(data.technologies);
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

// Draw Diagram with vis-network
function drawDiagram(diagramData) {
    const container = document.getElementById('network');
    
    const data = {
        nodes: new vis.DataSet(diagramData.nodes),
        edges: new vis.DataSet(diagramData.edges)
    };
    
    const options = {
        nodes: {
            borderWidth: 3,
            shadow: true,
            font: {
                size: 14,
                color: '#2C3E50',
                bold: true
            },
            margin: 20,
            chosen: true,
            fixed: {
                x: true,
                y: true
            }
        },
        edges: {
            width: 3,
            shadow: true,
            smooth: {
                type: 'straightCross',
                roundness: 0.2
            },
            font: {
                size: 12,
                color: '#2C3E50',
                bold: true
            }
        },
        physics: {
            enabled: false  // Fizik kapalı, manuel pozisyonlama
        },
        layout: {
            improvedLayout: false
        },
        interaction: {
            hover: true,
            tooltipDelay: 100,
            zoomView: true,
            dragView: true,
            selectConnectedEdges: false,
            dragNodes: false  // Node'ları sürüklemeyi engelle
        }
    };
    
    if (network) {
        network.destroy();
    }
    
    network = new vis.Network(container, data, options);
    
    // Fit to view immediately (no physics, so no stabilization needed)
    setTimeout(() => {
        network.fit({
            animation: {
                duration: 1000,
                easingFunction: 'easeInOutQuad'
            }
        });
    }, 100);
}

// Display Technologies
function displayTechnologies(technologies) {
    techList.innerHTML = '';
    
    // Teknolojileri node_id'ye göre sırala
    const sortedTechs = technologies.sort((a, b) => (a.node_id || 999) - (b.node_id || 999));
    
    // Teknolojileri diyagramdaki sırayla göster
    sortedTechs.forEach((tech) => {
        const card = document.createElement('div');
        card.className = 'tech-card';
        
        const nodeId = tech.node_id || 1;
        const nodeLabel = tech.node_label || `${tech.name}\n(${tech.description})`;
        
        card.innerHTML = `
            <div class="tech-number">${nodeId}</div>
            <h4>${tech.name}</h4>
            <span class="tech-category">${tech.category}</span>
            <p>${tech.description}</p>
            <div class="tech-use-case">
                <strong>Kullanım:</strong> ${tech.use_case}
            </div>
            <div class="tech-step">
                <strong>Mimari Adım:</strong> ${nodeId}. sıra (Diyagram ile aynı)
            </div>
            <div class="tech-node-label">
                <strong>Node Label:</strong> ${nodeLabel.replace(/\n/g, ' | ')}
            </div>
        `;
        
        techList.appendChild(card);
    });
}

// Show Loading
function showLoading(show) {
    loadingOverlay.style.display = show ? 'flex' : 'none';
}

// Show Status
function showStatus(type, message) {
    uploadStatus.className = `status-message ${type}`;
    uploadStatus.textContent = message;
    uploadStatus.style.display = 'block';
    
    setTimeout(() => {
        uploadStatus.style.display = 'none';
    }, 5000);
}

// Check server health on load
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        
        if (data.vector_store_ready) {
            showStatus('success', '✅ Vektör veritabanı hazır!');
        }
    } catch (error) {
        console.log('Server bağlantısı kontrol ediliyor...');
    }
}

// Check health on page load
checkHealth();

