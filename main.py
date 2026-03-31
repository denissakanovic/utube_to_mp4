from dataclasses import dataclass
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import yt_dlp


@dataclass
class AppState:
  root: tk.Tk
  url_var: tk.StringVar
  path_var: tk.StringVar
  status_var: tk.StringVar
  download_button: tk.Button | None = None


def choose_folder(state: AppState) -> None:
  folder = filedialog.askdirectory(initialdir=state.path_var.get() or os.getcwd())
  if folder:
    state.path_var.set(folder)

def set_status(state: AppState, text: str) -> None:
  state.status_var.set(text)

def enable_button(state: AppState) -> None:
  if state.download_button is not None:
    state.download_button.config(state="normal")

def disable_button(state: AppState) -> None:
  if state.download_button is not None:
    state.download_button.config(state="disabled")

def download_video(state: AppState) -> None:
  url = state.url_var.get().strip()
  save_dir = state.path_var.get().strip()

  if not url:
    messagebox.showerror("Error", "Please paste a YouTube URL.")
    return

  if not save_dir:
    messagebox.showerror("Error", "Please choose a download folder.")
    return

  os.makedirs(save_dir, exist_ok=True)
  disable_button(state)
  set_status(state, "Downloading...")

  thread = threading.Thread(target=run_download, args=(state, url, save_dir), daemon=True)
  thread.start()


def run_download(state: AppState, url: str, save_dir: str) -> None:
    def progress_hook(d: dict) -> None:
        status = d.get("status")

        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            downloaded = d.get("downloaded_bytes", 0)

            if total:
                percent = downloaded / total * 100
                text = f"Downloading... {percent:.1f}%"
            else:
                text = "Downloading..."

            state.root.after(0, lambda: set_status(state, text))

        elif status == "finished":
            state.root.after(0, lambda: set_status(state, "Processing video..."))

    ydl_opts = {
        "format": "mp4/bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "outtmpl": os.path.join(save_dir, "%(title)s.%(ext)s"),
        "noplaylist": True,
        "progress_hooks": [progress_hook],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        state.root.after(0, lambda: set_status(state, "Done. Video downloaded successfully."))
        state.root.after(0, lambda: messagebox.showinfo("Success", "Video downloaded successfully."))

    except Exception as e:
        state.root.after(0, lambda: set_status(state, "Download failed."))
        state.root.after(0, lambda: messagebox.showerror("Download Error", str(e)))

    finally:
        state.root.after(0, lambda: enable_button(state))


def build_ui(root: tk.Tk) -> AppState:
    root.title("YouTube MP4 Downloader")
    root.geometry("650x260")
    root.resizable(False, False)

    state = AppState(
        root=root,
        url_var=tk.StringVar(),
        path_var=tk.StringVar(value=os.path.join(os.getcwd(), "downloads")),
        status_var=tk.StringVar(value="> welcome_"
        ),
    )

    title = tk.Label(root, text="YouTube URL to MP4", font=("courier", 16, "bold"))
    title.pack(pady=(15, 10))

    url_frame = tk.Frame(root)
    url_frame.pack(fill="x", padx=20, pady=5)

    tk.Label(url_frame, text="YouTube URL:", width=14, anchor="w").pack(side="left")
    tk.Entry(url_frame, textvariable=state.url_var, width=60).pack(side="left", fill="x", expand=True)

    path_frame = tk.Frame(root)
    path_frame.pack(fill="x", padx=20, pady=5)

    tk.Label(path_frame, text="Save Folder:", width=14, anchor="w").pack(side="left")
    tk.Entry(path_frame, textvariable=state.path_var, width=48).pack(side="left", fill="x", expand=True)
    tk.Button(path_frame, text="Browse", command=lambda: choose_folder(state)).pack(side="left", padx=(8, 0))

    button_frame = tk.Frame(root)
    button_frame.pack(pady=18)

    download_button = tk.Button(
        button_frame,
        text="Download MP4",
        width=18,
        command=lambda: download_video(state),
    )

    download_button.pack()
    state.download_button = download_button

    status_label = tk.Label(root, textvariable=state.status_var, font=("courier", 11))
    status_label.pack(pady=(10, 0))

    return state

def main() -> None:
  root = tk.Tk()
  build_ui(root)
  root.mainloop()


if __name__ == "__main__":
  main()
