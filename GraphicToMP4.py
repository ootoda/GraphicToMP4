import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os
from pathlib import Path

class ImageToVideoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("画像スライドショー動画作成")
        self.root.geometry("650x650")
        
        # フォルダパス
        self.folder_path = tk.StringVar()
        
        # 設定変数
        self.duration_per_image = tk.DoubleVar(value=3.0)
        self.show_filename = tk.BooleanVar(value=True)
        self.use_transparency = tk.BooleanVar(value=True)
        self.fps = tk.IntVar(value=30)
        self.bg_color = tk.StringVar(value="#000000")
        
        self.create_widgets()
    
    def create_widgets(self):
        # フォルダ選択
        folder_frame = tk.LabelFrame(self.root, text="画像フォルダ選択", padx=10, pady=10)
        folder_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Entry(folder_frame, textvariable=self.folder_path, width=50).pack(side="left", padx=5)
        tk.Button(folder_frame, text="参照", command=self.select_folder).pack(side="left")
        
        # 設定
        settings_frame = tk.LabelFrame(self.root, text="設定", padx=10, pady=10)
        settings_frame.pack(fill="x", padx=10, pady=10)
        
        # 表示秒数
        duration_frame = tk.Frame(settings_frame)
        duration_frame.pack(fill="x", pady=5)
        tk.Label(duration_frame, text="1画像あたりの表示秒数:").pack(side="left")
        tk.Spinbox(duration_frame, from_=0.5, to=60.0, increment=0.5, 
                   textvariable=self.duration_per_image, width=10).pack(side="left", padx=5)
        tk.Label(duration_frame, text="秒").pack(side="left")
        
        # FPS
        fps_frame = tk.Frame(settings_frame)
        fps_frame.pack(fill="x", pady=5)
        tk.Label(fps_frame, text="動画のFPS:").pack(side="left")
        tk.Spinbox(fps_frame, from_=1, to=60, increment=1, 
                   textvariable=self.fps, width=10).pack(side="left", padx=5)
        
        # 背景色設定（より詳細な説明）
        bg_color_frame = tk.Frame(settings_frame)
        bg_color_frame.pack(fill="x", pady=5)
        tk.Label(bg_color_frame, text="背景色:").pack(side="left")
        self.bg_color_entry = tk.Entry(bg_color_frame, textvariable=self.bg_color, width=10)
        self.bg_color_entry.pack(side="left", padx=5)
        self.bg_color_preview = tk.Label(bg_color_frame, text="  ", bg=self.bg_color.get(), 
                                         width=3, relief="solid", borderwidth=1)
        self.bg_color_preview.pack(side="left", padx=2)
        tk.Button(bg_color_frame, text="選択", command=self.choose_bg_color).pack(side="left")
        
        # 背景色の説明を複数行で表示
        bg_desc_frame = tk.Frame(settings_frame)
        bg_desc_frame.pack(fill="x", pady=2)
        tk.Label(bg_desc_frame, text="  ※この色は以下の用途で使用されます:", 
                font=("Arial", 9), fg="blue").pack(anchor="w")
        tk.Label(bg_desc_frame, text="    ・画像の周囲の余白部分", 
                font=("Arial", 9)).pack(anchor="w")
        tk.Label(bg_desc_frame, text="    ・PNG画像の透明部分を塗りつぶす色", 
                font=("Arial", 9)).pack(anchor="w")
        
        # チェックボックス
        tk.Checkbutton(settings_frame, text="ファイル名を表示する", 
                      variable=self.show_filename).pack(anchor="w", pady=5)
        
        # 透明色処理のチェックボックス（説明を改善）
        transparency_frame = tk.Frame(settings_frame)
        transparency_frame.pack(fill="x", pady=5)
        tk.Checkbutton(transparency_frame, text="PNG透明部分を背景色で塗りつぶす", 
                      variable=self.use_transparency).pack(anchor="w")
        tk.Label(transparency_frame, text="  （オフにすると透明部分は黒になります）", 
                font=("Arial", 9), fg="gray").pack(anchor="w", padx=20)
        
        # プログレスバー
        self.progress_frame = tk.Frame(self.root)
        self.progress_frame.pack(fill="x", padx=10, pady=10)
        
        self.progress_label = tk.Label(self.progress_frame, text="")
        self.progress_label.pack()
        
        self.progress_bar = ttk.Progressbar(self.progress_frame, mode='determinate')
        self.progress_bar.pack(fill="x", pady=5)
        
        # 実行ボタン
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="動画を作成", command=self.create_video, 
                 bg="#4CAF50", fg="white", font=("Arial", 12, "bold"),
                 padx=20, pady=10).pack()
    
    def select_folder(self):
        folder = filedialog.askdirectory(title="画像フォルダを選択")
        if folder:
            self.folder_path.set(folder)
    
    def choose_bg_color(self):
        from tkinter import colorchooser
        color = colorchooser.askcolor(title="背景色を選択", initialcolor=self.bg_color.get())
        if color[1]:
            self.bg_color.set(color[1])
            self.bg_color_preview.config(bg=color[1])
    
    def hex_to_rgb(self, hex_color):
        hex_color = hex_color.lstrip('#')
        try:
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        except:
            return (0, 0, 0)  # デフォルトは黒
    
    def get_image_files(self, folder):
        extensions = ['.png', '.jpg', '.jpeg', '.bmp', '.gif']
        files = []
        for ext in extensions:
            files.extend(Path(folder).glob(f'*{ext}'))
            files.extend(Path(folder).glob(f'*{ext.upper()}'))
        return sorted(files)
    
    def add_text_to_image(self, img_array, text, position='bottom'):
        h, w = img_array.shape[:2]
        pil_img = Image.fromarray(cv2.cvtColor(img_array, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(pil_img)
        
        try:
            font = ImageFont.truetype("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 30)
        except:
            try:
                font = ImageFont.truetype("C:\\Windows\\Fonts\\msgothic.ttc", 30)
            except:
                font = ImageFont.load_default()
        
        # テキストのバウンディングボックスを取得
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # 背景の矩形
        x = (w - text_width) // 2
        y = h - text_height - 20 if position == 'bottom' else 20
        
        draw.rectangle([x-10, y-5, x+text_width+10, y+text_height+5], 
                      fill=(0, 0, 0, 180))
        draw.text((x, y), text, font=font, fill=(255, 255, 255))
        
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    
    def process_image(self, img_path, target_size):
        img = Image.open(img_path)
        
        # 背景色を取得
        bg_color_rgb = self.hex_to_rgb(self.bg_color.get())
        
        # 透明度の処理
        if img.mode == 'RGBA':
            if self.use_transparency.get():
                # 指定された背景色で透明部分を塗りつぶし
                background = Image.new('RGB', img.size, bg_color_rgb)
                # アルファチャンネルをマスクとして使用して合成
                background.paste(img, mask=img.split()[3])
                img = background
            else:
                # チェックが外れている場合は単純にRGBに変換（透明部分は黒になる）
                img = img.convert('RGB')
        else:
            # RGBA以外の画像は単純にRGBに変換
            img = img.convert('RGB')
        
        # アスペクト比を保ったままリサイズ
        img.thumbnail(target_size, Image.Resampling.LANCZOS)
        
        # 中央配置のための新しい画像を作成（指定された背景色）
        new_img = Image.new('RGB', target_size, bg_color_rgb)
        x = (target_size[0] - img.width) // 2
        y = (target_size[1] - img.height) // 2
        new_img.paste(img, (x, y))
        
        return cv2.cvtColor(np.array(new_img), cv2.COLOR_RGB2BGR)
    
    def create_video(self):
        folder = self.folder_path.get()
        if not folder or not os.path.exists(folder):
            messagebox.showerror("エラー", "有効なフォルダを選択してください")
            return
        
        image_files = self.get_image_files(folder)
        if not image_files:
            messagebox.showerror("エラー", "画像ファイルが見つかりません")
            return
        
        # 出力ファイル名を選択
        output_file = filedialog.asksaveasfilename(
            defaultextension=".mp4",
            filetypes=[("MP4 files", "*.mp4"), ("All files", "*.*")],
            title="保存先を選択"
        )
        
        if not output_file:
            return
        
        try:
            # 最初の画像からサイズを決定
            first_img = Image.open(image_files[0])
            video_size = (1920, 1080)  # Full HD
            
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            fps = self.fps.get()
            out = cv2.VideoWriter(output_file, fourcc, fps, video_size)
            
            frames_per_image = int(self.duration_per_image.get() * fps)
            total_images = len(image_files)
            
            self.progress_bar['maximum'] = total_images
            self.progress_bar['value'] = 0
            
            for idx, img_path in enumerate(image_files):
                self.progress_label.config(text=f"処理中: {idx+1}/{total_images} - {img_path.name}")
                self.root.update()
                
                # 画像を処理
                frame = self.process_image(img_path, target_size=video_size)
                
                # ファイル名を追加
                if self.show_filename.get():
                    frame = self.add_text_to_image(frame, img_path.name)
                
                # フレームを追加
                for _ in range(frames_per_image):
                    out.write(frame)
                
                self.progress_bar['value'] = idx + 1
                self.root.update()
            
            out.release()
            
            self.progress_label.config(text="完了!")
            messagebox.showinfo("完了", f"動画を作成しました:\n{output_file}")
            
        except Exception as e:
            messagebox.showerror("エラー", f"動画作成中にエラーが発生しました:\n{str(e)}")
            self.progress_label.config(text="エラー")

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageToVideoApp(root)
    root.mainloop()