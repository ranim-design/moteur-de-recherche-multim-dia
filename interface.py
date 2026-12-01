import sys
import os
import subprocess
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                              QHBoxLayout, QLabel, QLineEdit, QPushButton,
                              QRadioButton, QButtonGroup, QScrollArea,
                              QFileDialog)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap
from rechercheClassique import classic_search
from rechercheWhoosh import whoosh_search
from rechercheImage import image_search

DATA_DIR = "Data"

# ─── couleurs ────────────────────────────────────────────────
BG      = "#1a1a2e"
CARD_BG = "#16213e"
BORDER  = "#0f3460"
ACCENT  = "#2b9397"
ACCENT2 = "#3677c7"
TEXT    = "#ffffff"
MUTED   = "#a0a0b0"

def get_doc_content(filename):
    path = os.path.join(DATA_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

# ─── recherche sémantique via subprocess ─────────────────────
def semantic_search(query):
    result = subprocess.run(
        [sys.executable, 'rechercheSemantique.py', query],
        capture_output=True, text=True, encoding='utf-8'
    )
    results = []
    for line in result.stdout.strip().split('\n'):
        if '|' in line:
            filename, score = line.split('|')
            results.append((filename.strip(), score.strip()))
    return results


class ResultCard(QWidget):
    def __init__(self, filename, score, is_image=False, parent=None):
        super().__init__(parent)
        self.expanded = False
        self.setStyleSheet(f"background-color: {CARD_BG}; border-radius: 12px;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 12, 20, 12)
        layout.setSpacing(0)

        # ── bouton titre ──
        icon = "🖼️" if is_image else "📄"
        self.title_btn = QPushButton(f"{icon} {os.path.basename(filename)}  —  score: {score}")
        self.title_btn.setFont(QFont("Segoe UI", 14))
        self.title_btn.setCursor(Qt.PointingHandCursor)
        self.title_btn.setStyleSheet(f"""
            QPushButton {{
                color: {TEXT}; background: transparent;
                border: none; text-align: left; padding: 10px 0;
            }}
            QPushButton:hover {{ color: {ACCENT}; }}
        """)
        self.title_btn.clicked.connect(self.toggle)
        layout.addWidget(self.title_btn)

        # ── contenu (caché par défaut) ──
        self.content_widget = QWidget()
        self.content_widget.setVisible(False)
        content_layout = QVBoxLayout(self.content_widget)
        content_layout.setContentsMargins(0, 12, 0, 12)

        if is_image:
            self.content_label = QLabel()
            self.content_label.setAlignment(Qt.AlignCenter)
            pixmap = QPixmap(filename)
            if not pixmap.isNull():
                self.content_label.setPixmap(pixmap.scaledToWidth(300, Qt.SmoothTransformation))
        else:
            self.content_label = QLabel(get_doc_content(filename))
            self.content_label.setWordWrap(True)
            self.content_label.setFont(QFont("Segoe UI", 13))
            self.content_label.setStyleSheet(f"color: {MUTED};")

        content_layout.addWidget(self.content_label)
        layout.addWidget(self.content_widget)

    def toggle(self):
        self.expanded = not self.expanded
        self.content_widget.setVisible(self.expanded)
        color = ACCENT if self.expanded else TEXT
        hover = "" if self.expanded else f"QPushButton:hover {{ color: {ACCENT}; }}"
        self.title_btn.setStyleSheet(f"""
            QPushButton {{
                color: {color}; background: transparent;
                border: none; text-align: left; padding: 10px 0;
            }}
            {hover}
        """)


class SearchEngine(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Moteur de Recherche Multimédia")
        self.setFixedSize(1760, 960)
        self.setStyleSheet(f"background-color: {BG};")
        self.initUI()

    def initUI(self):
        central = QWidget()
        self.setCentralWidget(central)
        main = QVBoxLayout(central)
        main.setContentsMargins(80, 50, 80, 50)
        main.setSpacing(30)

        # ── titre ──
        title = QLabel("Moteur de Recherche")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 56, QFont.Bold))
        title.setStyleSheet(f"color: {ACCENT};")
        main.addWidget(title)

        subtitle = QLabel("Recherche Classique · Sémantique · Whoosh · Image")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setFont(QFont("Segoe UI", 18))
        subtitle.setStyleSheet(f"color: {MUTED};")
        main.addWidget(subtitle)

        # ── barre de recherche ──
        search_row = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Entrez vos mots clés...")
        self.search_input.setFixedHeight(65)
        self.search_input.setFont(QFont("Segoe UI", 16))
        self.search_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {CARD_BG}; color: {TEXT};
                border: 2px solid {BORDER}; border-radius: 12px; padding: 0 24px;
            }}
            QLineEdit:focus {{ border: 2px solid {ACCENT}; }}
        """)
        self.search_input.returnPressed.connect(self.search)

        self.search_btn = QPushButton("Rechercher")
        self.search_btn.setFixedSize(220, 65)
        self.search_btn.setFont(QFont("Segoe UI", 15, QFont.Bold))
        self.search_btn.setCursor(Qt.PointingHandCursor)
        self.search_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {ACCENT}; color: white;
                border-radius: 12px; border: none;
            }}
            QPushButton:hover {{ background-color: {ACCENT2}; }}
        """)
        self.search_btn.clicked.connect(self.search)

        self.browse_btn = QPushButton("📁 Image")
        self.browse_btn.setFixedSize(150, 65)
        self.browse_btn.setFont(QFont("Segoe UI", 14))
        self.browse_btn.setCursor(Qt.PointingHandCursor)
        self.browse_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {BORDER}; color: {TEXT};
                border-radius: 12px; border: none;
            }}
            QPushButton:hover {{ background-color: {ACCENT}; }}
        """)
        self.browse_btn.clicked.connect(self.browse_image)

        search_row.addWidget(self.search_input)
        search_row.addWidget(self.search_btn)
        search_row.addWidget(self.browse_btn)
        main.addLayout(search_row)

        # ── radio buttons ──
        radio_row = QHBoxLayout()
        radio_row.setSpacing(60)
        self.button_group = QButtonGroup()
        radio_style = f"""
            QRadioButton {{ color: {MUTED}; font-size: 17px; spacing: 12px; }}
            QRadioButton:checked {{ color: {ACCENT}; }}
            QRadioButton::indicator {{ width: 20px; height: 20px; }}
        """
        self.radio_classic  = QRadioButton("Recherche Classique (TF-IDF)")
        self.radio_semantic = QRadioButton("Recherche Sémantique")
        self.radio_whoosh   = QRadioButton("Recherche Whoosh")
        self.radio_classic.setChecked(True)
        for r in [self.radio_classic, self.radio_semantic, self.radio_whoosh]:
            r.setStyleSheet(radio_style)
            self.button_group.addButton(r)
            radio_row.addWidget(r)
        radio_row.setAlignment(Qt.AlignCenter)
        main.addLayout(radio_row)

        # ── zone résultats ──
        self.results_label = QLabel("Résultats:")
        self.results_label.setFont(QFont("Segoe UI", 15, QFont.Bold))
        self.results_label.setStyleSheet(f"color: {MUTED};")
        main.addWidget(self.results_label)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet(f"""
            QScrollArea {{ border: 2px solid {BORDER}; border-radius: 12px; background-color: {CARD_BG}; }}
            QScrollBar:vertical {{ background: {CARD_BG}; width: 10px; }}
            QScrollBar::handle:vertical {{ background: {BORDER}; border-radius: 5px; }}
        """)
        self.results_container = QWidget()
        self.results_container.setStyleSheet(f"background-color: {CARD_BG};")
        self.results_layout = QVBoxLayout(self.results_container)
        self.results_layout.setAlignment(Qt.AlignTop)
        self.results_layout.setSpacing(10)
        self.results_layout.setContentsMargins(20, 20, 20, 20)
        self.scroll_area.setWidget(self.results_container)
        main.addWidget(self.scroll_area)

    def clear_results(self):
        while self.results_layout.count():
            item = self.results_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def display_results(self, results, is_image=False):
        self.clear_results()
        if not results:
            lbl = QLabel("Aucun document trouvé.")
            lbl.setFont(QFont("Segoe UI", 14))
            lbl.setStyleSheet(f"color: {MUTED};")
            self.results_layout.addWidget(lbl)
            return
        self.results_label.setText(f"Résultats: {len(results)} document(s) trouvé(s)")
        for filename, score in results:
            self.results_layout.addWidget(ResultCard(filename, score, is_image=is_image))

    def search(self):
        query = self.search_input.text().strip()
        if not query:
            return
        if self.radio_classic.isChecked():
            results = classic_search(query)
        elif self.radio_semantic.isChecked():
            results = semantic_search(query)
        else:
            results = whoosh_search(query)
        self.display_results(results, is_image=False)

    def browse_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Choisir une image", "", "Images (*.jpg *.jpeg *.png)")
        if path:
            self.display_results(image_search(path), is_image=True)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SearchEngine()
    window.show()
    sys.exit(app.exec_())