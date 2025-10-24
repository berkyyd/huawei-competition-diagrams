from openai import OpenAI
from typing import List, Dict
import json
import re

class RAGEngine:
    def __init__(self, api_key: str, vector_store):
        self.client = OpenAI(api_key=api_key)
        self.vector_store = vector_store
    
    def get_recommendations(self, query: str) -> Dict:
        """Kullanıcı sorusuna göre teknoloji önerileri al"""
        
        # 1. FAISS'ten ilgili dokümanları al
        relevant_docs = self.vector_store.search(query, k=8)
        
        if not relevant_docs:
            return {
                "technologies": [],
                "diagram_data": {"nodes": [], "edges": []},
                "explanation": "Henüz vektör veritabanında veri yok. Lütfen önce PDF yükleyin."
            }
        
        # 2. Context oluştur
        context = "\n\n".join([doc["document"]["text"] for doc in relevant_docs])
        
        # 3. OpenAI ile analiz et ve teknolojileri çıkar
        prompt = f"""Kullanıcının projesi: {query}

Huawei Cloud teknolojileri hakkında bilgiler:
{context}

Yukarıdaki bilgilere dayanarak, kullanıcının projesi için uygun Huawei Cloud teknolojilerini belirle.
Teknolojileri mantıklı mimari sırasına göre düzenle (altyapı -> veri -> işleme -> güvenlik -> analitik).

Yanıtını aşağıdaki JSON formatında ver:
{{
    "technologies": [
        {{
            "name": "Huawei Cloud Servis Adı",
            "category": "Kategori (Storage, AI, Database, Compute, Network, Security, Analytics, Other)",
            "description": "Kısa açıklama",
            "use_case": "Bu projede nasıl kullanılabilir",
            "node_id": 1,
            "node_label": "Servis Adı\\n(Kısa görev açıklaması)"
        }}
    ],
    "relationships": [
        {{
            "from": "Servis1",
            "to": "Servis2",
            "type": "veri akışı türü"
        }}
    ],
    "explanation": "Genel açıklama ve mimari öneri. Diyagram flow açıklaması."
}}

Sadece JSON yanıtı ver, başka açıklama ekleme."""

        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Sen Huawei Cloud teknolojileri konusunda uzman bir mimarsın. Kullanıcıların projelerine uygun teknolojileri öneriyor ve mimari diyagramlar oluşturuyorsun."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        # JSON parse et
        try:
            content = response.choices[0].message.content
            print(f"\n[DEBUG] GPT-4 Response:\n{content}\n")
            gpt_result = json.loads(content)
            
            # GPT-4 yanlış format döndürüyorsa düzelt
            if "nodes" in gpt_result and "edges" in gpt_result:
                print("[INFO] GPT-4 returned nodes/edges format, converting to technologies format")
                result = self._convert_nodes_to_technologies(gpt_result)
            else:
                result = gpt_result
                
        except json.JSONDecodeError as e:
            print(f"[ERROR] JSON Parse Error: {e}")
            # JSON parse edilemezse, raw text'ten çıkarmaya çalış
            content = response.choices[0].message.content
            result = self._extract_from_text(content)
        
        # 4. Diyagram verisi oluştur
        diagram_data = self._create_diagram_data(result)
        
        # Teknolojileri diyagramdaki sırayla döndür (tutarlılık için)
        technologies = result.get("technologies", [])
        print(f"\n[DEBUG] Technologies count: {len(technologies)}")
        
        if not technologies:
            print("[WARNING] No technologies found, creating fallback")
            # Fallback: Basit teknoloji listesi oluştur
            technologies = [
                {
                    "name": "OBS",
                    "category": "Storage",
                    "description": "Object Storage Service",
                    "use_case": "Veri depolama",
                    "node_id": 1,
                    "node_label": "OBS\n(Veri depolama)"
                },
                {
                    "name": "RDS",
                    "category": "Database", 
                    "description": "Relational Database Service",
                    "use_case": "Veritabanı yönetimi",
                    "node_id": 2,
                    "node_label": "RDS\n(Veritabanı yönetimi)"
                }
            ]
        
        sorted_technologies = self._sort_technologies_by_priority(technologies)
        
        return {
            "technologies": sorted_technologies,  # Sıralı teknolojiler
            "diagram_data": diagram_data,
            "explanation": result.get("explanation", "Mimari diyagram oluşturuldu.")
        }
    
    def _convert_nodes_to_technologies(self, gpt_result: Dict) -> Dict:
        """GPT-4'ün nodes/edges formatını technologies formatına çevir"""
        nodes = gpt_result.get("nodes", [])
        edges = gpt_result.get("edges", [])
        
        technologies = []
        for node in nodes:
            if node.get("id") == "project" or node.get("label") == "Projeniz":
                continue
                
            # Label'dan servis adını çıkar
            label = node.get("label", "")
            if "\n" in label:
                service_name = label.split("\n")[0]
                description = label.split("\n")[1].replace("(", "").replace(")", "")
            else:
                service_name = label
                description = "Huawei Cloud servisi"
            
            # Renk'ten kategori belirle
            color = node.get("color", "grey")
            category_map = {
                "blue": "Storage",
                "green": "AI", 
                "orange": "Compute",
                "purple": "Database",
                "grey": "Network",
                "red": "Security"
            }
            category = category_map.get(color, "Other")
            
            technologies.append({
                "name": service_name,
                "category": category,
                "description": description,
                "use_case": f"{service_name} kullanımı",
                "node_id": node.get("id", 1),
                "node_label": label
            })
        
        # Relationships oluştur
        relationships = []
        for edge in edges:
            from_id = edge.get("from")
            to_id = edge.get("to")
            if from_id and to_id:
                # Node ID'lerden servis adlarını bul
                from_service = next((n.get("label", "").split("\n")[0] for n in nodes if n.get("id") == from_id), "")
                to_service = next((n.get("label", "").split("\n")[0] for n in nodes if n.get("id") == to_id), "")
                if from_service and to_service:
                    relationships.append({
                        "from": from_service,
                        "to": to_service,
                        "type": "veri akışı"
                    })
        
        return {
            "technologies": technologies,
            "relationships": relationships,
            "explanation": gpt_result.get("explanation", "Mimari diyagram oluşturuldu.")
        }
    
    def _extract_from_text(self, text: str) -> Dict:
        """Text'ten yapılandırılmış veri çıkar"""
        print(f"[DEBUG] Extracting from text: {text[:200]}...")
        
        # Basit bir fallback mekanizması
        return {
            "technologies": [
                {
                    "name": "OBS",
                    "category": "Storage",
                    "description": "Object Storage Service",
                    "use_case": "Veri depolama",
                    "node_id": 1,
                    "node_label": "OBS\n(Veri depolama)"
                },
                {
                    "name": "RDS",
                    "category": "Database",
                    "description": "Relational Database Service", 
                    "use_case": "Veritabanı yönetimi",
                    "node_id": 2,
                    "node_label": "RDS\n(Veritabanı yönetimi)"
                }
            ],
            "relationships": [],
            "explanation": "Fallback mimari diyagram oluşturuldu."
        }
    
    def _create_diagram_data(self, result: Dict) -> Dict:
        """vis-network için diyagram verisi oluştur - mantıklı mimari akış"""
        nodes = []
        edges = []
        
        # Teknolojileri node_id'ye göre sırala
        technologies = result.get("technologies", [])
        print(f"[DEBUG] Creating diagram with {len(technologies)} technologies")
        
        if not technologies:
            print("[ERROR] No technologies to create diagram")
            return {"nodes": [], "edges": []}
            
        sorted_techs = sorted(technologies, key=lambda x: x.get("node_id", 999))
        
        # Kullanıcı projesini başa ekle
        nodes.append({
            "id": "project",
            "label": "🎯 Projeniz",
            "color": "#FFD700",
            "shape": "ellipse",
            "font": {"size": 18, "bold": True},
            "borderWidth": 4,
            "shadow": True,
            "x": 0,
            "y": 0,
            "fixed": {"x": True, "y": True}
        })
        
        # Node'ları oluştur (mantıklı sıralı)
        for tech in sorted_techs:
            node_id = tech.get("node_id", 1)
            # Kategoriye göre renk
            color = self._get_color_by_category_new(tech.get("category", "Other"))
            
            # Node label (servis adı + görev açıklaması)
            label = tech.get("node_label", f"{tech['name']}\n({tech.get('description', '')})")
            
            # Yatay pozisyon hesapla
            x_pos = node_id * 300  # Her node 300px aralıkla
            
            nodes.append({
                "id": node_id,
                "label": label,
                "title": f"{node_id}. {tech['name']}\n\nKategori: {tech.get('category', 'Other')}\n\n{tech.get('description', '')}\n\nKullanım: {tech.get('use_case', '')}",
                "color": color,
                "shape": "box",
                "font": {"size": 14, "bold": True},
                "borderWidth": 3,
                "shadow": True,
                "x": x_pos,
                "y": 0,
                "fixed": {"x": True, "y": True}
            })
        
        # Ana sıralı bağlantılar oluştur (project -> 1 -> 2 -> 3...)
        for i, tech in enumerate(sorted_techs):
            node_id = tech.get("node_id", 1)
            if i == 0:
                # İlk teknolojiyi projeye bağla
                edges.append({
                    "from": "project",
                    "to": node_id,
                    "arrows": "to",
                    "color": {"color": "#FF6B6B", "width": 4},
                    "label": "Başla",
                    "font": {"size": 12, "bold": True, "color": "#FF6B6B"}
                })
            else:
                # Sonraki teknolojileri öncekine bağla
                prev_node_id = sorted_techs[i-1].get("node_id", 1)
                edges.append({
                    "from": prev_node_id,
                    "to": node_id,
                    "arrows": "to",
                    "color": {"color": "#4ECDC4", "width": 4},
                    "label": f"→ {node_id}",
                    "font": {"size": 12, "bold": True, "color": "#4ECDC4"}
                })
        
        # Ek ilişkileri ekle (dashed lines)
        relationships = result.get("relationships", [])
        tech_names = {tech["name"]: tech.get("node_id", 1) for tech in sorted_techs}
        
        for rel in relationships:
            from_id = tech_names.get(rel.get("from"))
            to_id = tech_names.get(rel.get("to"))
            
            if from_id is not None and to_id is not None and from_id != to_id:
                # Geri dönüş mü yoksa ileri mi?
                is_backward = from_id > to_id
                edge_color = "#FFA500" if is_backward else "#95A5A6"  # Turuncu geri dönüş için
                
                edges.append({
                    "from": from_id,
                    "to": to_id,
                    "label": rel.get("type", ""),
                    "arrows": "to",
                    "color": {"color": edge_color},
                    "dashes": True,
                    "width": 2,
                    "font": {"size": 10, "color": edge_color}
                })
        
        return {
            "nodes": nodes,
            "edges": edges
        }
    
    def _sort_technologies_by_priority(self, technologies: List[Dict]) -> List[Dict]:
        """Teknolojileri mimari öncelik sırasına göre düzenle"""
        
        # Mimari katmanlarına göre öncelik sırası
        priority_order = {
            # 1. Temel Altyapı
            "Compute": 1,
            "Network": 2,
            "Storage": 3,
            
            # 2. Veri Katmanı
            "Database": 4,
            "Cache": 5,
            
            # 3. Uygulama Katmanı
            "Container": 6,
            "API": 7,
            "Message": 8,
            
            # 4. Güvenlik
            "Security": 9,
            
            # 5. Analitik ve AI
            "Analytics": 10,
            "AI": 11,
            "IoT": 12,
            
            # 6. Diğer
            "Other": 13
        }
        
        # Teknolojileri kategorilerine göre sırala
        def get_priority(tech):
            category = tech.get("category", "Other")
            return priority_order.get(category, 13)
        
        # Önce kategoriye göre, sonra alfabetik olarak sırala
        sorted_techs = sorted(technologies, key=lambda x: (get_priority(x), x.get("name", "")))
        
        return sorted_techs
    
    def _get_color_by_category_new(self, category: str) -> str:
        """Kategoriye göre renk döndür - yeni renk paleti"""
        colors = {
            # Veri Depolama: mavi
            "Storage": "#3498DB",
            "Cache": "#5DADE2",
            
            # AI İşleme: yeşil
            "AI": "#2ECC71",
            "Analytics": "#58D68D",
            
            # Otomasyon/Serverless: turuncu
            "Compute": "#E67E22",
            "Container": "#F39C12",
            "Serverless": "#D68910",
            
            # Veritabanı: mor
            "Database": "#9B59B6",
            
            # Ağ / Dağıtım: gri
            "Network": "#7F8C8D",
            "CDN": "#95A5A6",
            
            # Güvenlik: kırmızı
            "Security": "#E74C3C",
            
            # Diğer
            "Other": "#95A5A6"
        }
        return colors.get(category, colors["Other"])
    
    def _get_color_by_category(self, category: str) -> str:
        """Kategoriye göre renk döndür - eski sistem"""
        colors = {
            "Compute": "#FF6B6B",
            "Storage": "#4ECDC4",
            "Network": "#45B7D1",
            "AI": "#FFA07A",
            "Database": "#98D8C8",
            "Security": "#F7DC6F",
            "Analytics": "#BB8FCE",
            "Container": "#85C1E2",
            "IoT": "#F8B739",
            "Other": "#95A5A6"
        }
        return colors.get(category, colors["Other"])

