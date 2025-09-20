import asyncio
import tkinter as tk
from tkinter import ttk
from downloads import *
from pathlib import Path

Path("../temp").mkdir(parents=True,exist_ok=True)
Path("../dest").mkdir(parents=True,exist_ok=True)
        
#url ="https://dl5.dlhas.ir/hosein/Game/September2025/13/City.Game.Studio.v1.24.0-I_KnoW_www.Downloadha.com_.rar"
url="https://dl2.soft98.ir/soft/i/Internet.Download.Manager.6.42.45.rar?1758387846"
threads = 8
async def loop():
    newDownload = Download(url,int(threads))
    await newDownload.run()
asyncio.run(loop())















