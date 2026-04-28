import customtkinter as ctk
import time
import random

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ProcessoCard(ctk.CTkFrame):
    def __init__(self, master, nome, tempo, comando_excluir, **kwargs):
        super().__init__(master, fg_color="#2d5a88", width=150, height=90, corner_radius=12, **kwargs)
        self.pack_propagate(False)
        self.label_nome = ctk.CTkLabel(self, text=nome, font=("Roboto", 14, "bold"), text_color="white", wraplength=100)
        self.label_nome.pack(pady=(20, 0), padx=(10, 25))
        self.label_tempo = ctk.CTkLabel(self, text=f"{tempo}", font=("Roboto", 12), text_color="#bdc3c7")
        self.label_tempo.pack(pady=(2, 5))
        self.btn_fechar = ctk.CTkButton(self, text="✕", width=22, height=22, corner_radius=11, fg_color="#c0392b",
                                        command=comando_excluir)
        self.btn_fechar.place(x=120, y=5)
        self.btn_fechar.lift()


class SimuladorFIFO(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("OS Simulator - FIFO")
        self.geometry("1000x750")
        self.configure(fg_color="black")

        self.fila_processos, self.cards_visuais = [], []
        self.simulacao_ativa = self.pausado = False

        # --- Sidebar ---
        self.sidebar = ctk.CTkFrame(self, width=250, fg_color="#101010")
        self.sidebar.pack(side="left", fill="y", padx=10, pady=10)

        ctk.CTkLabel(self.sidebar, text="⚙️ Configurações", font=("Roboto", 20, "bold")).pack(pady=20)
        self.entry_nome = ctk.CTkEntry(self.sidebar, placeholder_text="Nome");
        self.entry_nome.pack(pady=5, padx=20)
        self.entry_tempo = ctk.CTkEntry(self.sidebar, placeholder_text="Tempo");
        self.entry_tempo.pack(pady=5, padx=20)
        ctk.CTkButton(self.sidebar, text="+ Adicionar Processo", command=self.adicionar_processo).pack(pady=10)
        ctk.CTkButton(self.sidebar, text="⚠️ Adicionar Erro", fg_color="#8e44ad", command=self.adicionar_crash).pack(
            pady=5)

        self.entry_contexto = ctk.CTkEntry(self.sidebar);
        self.entry_contexto.insert(0, "0.5");
        self.entry_contexto.pack(pady=5, padx=20)
        self.check_cs_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(self.sidebar, text="Context Switch", variable=self.check_cs_var,
                        command=self.alternar_entrada_contexto).pack(pady=10)

        ctk.CTkFrame(self.sidebar, height=2, fg_color="white").pack(fill="x", padx=15, pady=10)
        self.btn_rodar = ctk.CTkButton(self.sidebar, text="▶ Iniciar", fg_color="transparent", border_width=2,
                                       border_color="white", command=self.executar_fifo)
        self.btn_rodar.pack(pady=4, padx=20)
        self.btn_pausa = ctk.CTkButton(self.sidebar, text="⏸ Pausar", fg_color="transparent", border_width=2,
                                       border_color="white", command=self.alternar_pausa)
        self.btn_pausa.pack(pady=4, padx=20)
        ctk.CTkButton(self.sidebar, text="🔄 Reiniciar", fg_color="transparent", border_width=2, border_color="white",
                      command=self.reiniciar_tudo).pack(pady=4, padx=20)

        # --- Main Area ---
        self.main_area = ctk.CTkFrame(self, fg_color="black");
        self.main_area.pack(side="right", expand=True, fill="both", padx=10, pady=10)
        self.timer_label = ctk.CTkLabel(self.main_area, text="⏱️ Tempo de CPU: 0.0s", font=("Roboto", 22, "bold"),
                                        text_color="#f1c40f")
        self.timer_label.pack(pady=(5, 10), anchor="w")
        self.container_fila = ctk.CTkScrollableFrame(self.main_area, orientation="horizontal", height=150,
                                                     label_text="Fila de Espera");
        self.container_fila.pack(fill="x", pady=10)
        self.gantt_canvas = ctk.CTkCanvas(self.main_area, height=80, bg="#1a1a1a", highlightthickness=0);
        self.gantt_canvas.pack(fill="x", pady=5)
        self.log_text = ctk.CTkTextbox(self.main_area, height=200);
        self.log_text.pack(fill="both", pady=20)

    def alternar_entrada_contexto(self):
        state = "normal" if self.check_cs_var.get() else "disabled"
        self.entry_contexto.configure(state=state)

    def adicionar_processo(self):
        nome, tempo = self.entry_nome.get(), self.entry_tempo.get()
        if nome and tempo.isdigit():
            d = {"nome": nome, "tempo": int(tempo), "travado": False}
            self.fila_processos.append(d)
            card = ProcessoCard(self.container_fila, nome, f"{tempo}s", lambda p=d: self.remover_um(p))
            card.pack(side="left", padx=10, pady=10);
            self.cards_visuais.append({"dados": d, "card": card})

    def adicionar_crash(self):
        d = {"nome": f"BUG-{len(self.fila_processos) + 1}", "tempo": 0, "travado": True}
        self.fila_processos.append(d)
        card = ProcessoCard(self.container_fila, d["nome"], "∞", lambda p=d: self.remover_um(p))
        card.configure(fg_color="#8e44ad");
        card.pack(side="left", padx=10, pady=10);
        self.cards_visuais.append({"dados": d, "card": card})

    def remover_um(self, p_dados):
        for item in self.cards_visuais[:]:
            if item["dados"] == p_dados: item["card"].destroy(); self.cards_visuais.remove(
                item); self.fila_processos.remove(p_dados)

    def reiniciar_tudo(self):
        self.simulacao_ativa = self.pausado = False
        for i in self.cards_visuais: i["card"].destroy()
        if hasattr(self, 'linha_tempo'):
            try:
                self.linha_tempo.destroy()
            except:
                pass
        self.fila_processos, self.cards_visuais = [], []
        self.log_text.delete("1.0", "end");
        self.gantt_canvas.delete("all");
        self.timer_label.configure(text="⏱️ Tempo de CPU: 0.0s");
        self.btn_rodar.configure(state="normal")

    def alternar_pausa(self):
        if self.simulacao_ativa: self.pausado = not self.pausado

    def executar_fifo(self):
        if not self.fila_processos: return
        self.simulacao_ativa, tempo_global, gantt_x, fps, escala = True, 0.0, 10, 20, 30
        self.btn_rodar.configure(state="disabled")
        self.linha_tempo = ctk.CTkFrame(self.container_fila, width=4, fg_color="#f1c40f", height=90);
        self.linha_tempo.place(x=0, y=30)

        for i, item in enumerate(self.cards_visuais):
            if not self.simulacao_ativa: return
            p, card = item["dados"], item["card"]

            # Context Switch
            if self.check_cs_var.get():
                t_cs = float(self.entry_contexto.get())
                self.linha_tempo.configure(fg_color="#c0392b")
                self.gantt_canvas.create_rectangle(gantt_x, 10, gantt_x + (t_cs * escala), 50, fill="#c0392b")
                for _ in range(int(t_cs * fps)):
                    while self.pausado and self.simulacao_ativa: self.update(); time.sleep(0.1)
                    if not self.simulacao_ativa: return
                    tempo_global += 1 / fps;
                    self.timer_label.configure(text=f"⏱️ Tempo: {tempo_global:.1f}s");
                    self.update();
                    time.sleep(1 / fps)
                gantt_x += (t_cs * escala)

            # Execução
            self.linha_tempo.configure(fg_color="#f1c40f");
            card.configure(fg_color="#e67e22")
            largura = p['tempo'] * escala if not p['travado'] else 150
            self.gantt_canvas.create_rectangle(gantt_x, 10, gantt_x + largura, 50,
                                               fill="#8e44ad" if p['travado'] else "#27ae60")
            if p['travado']:
                while self.simulacao_ativa:
                    while self.pausado: self.update(); time.sleep(0.1)
                    tempo_global += 1 / fps;
                    self.timer_label.configure(text=f"⏱️ Tempo: {tempo_global:.1f}s");
                    self.linha_tempo.place(x=75 + random.randint(-2, 2), y=30);
                    self.update();
                    time.sleep(1 / fps)
                return

            passos = int(p['tempo'] * fps)
            for _ in range(passos):
                while self.pausado and self.simulacao_ativa: self.update(); time.sleep(0.1)
                if not self.simulacao_ativa: return
                tempo_global += 1 / fps;
                self.timer_label.configure(text=f"⏱️ Tempo: {tempo_global:.1f}s");
                self.linha_tempo.place(x=i * 170 + (_ * 170 / passos), y=30);
                self.update();
                time.sleep(1 / fps)
            gantt_x += largura;
            card.configure(fg_color="#27ae60")

        self.linha_tempo.destroy();
        self.btn_rodar.configure(state="normal");
        self.simulacao_ativa = False


if __name__ == "__main__":
    app = SimuladorFIFO();
    app.mainloop()
