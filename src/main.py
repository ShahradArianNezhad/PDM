import asyncio
from downloads import *
from pathlib import Path
import rich
import clipboard
import os

download_dest_location = "../dest"
temp_location = "../temp"

Path(temp_location).mkdir(parents=True,exist_ok=True)
Path(download_dest_location).mkdir(parents=True,exist_ok=True)
        
#url="https://dl6.dlhas.ir/hosein/game/August2020/09/The.Henry.Stickmin.Collection-PLAZA_www.Downloadha.com_.rar"

threads = 8

async def print_status(downloads:list[Download]):
    while True:
        _=await asyncio.gather(*(d.get_status() for d in downloads))
        await asyncio.sleep(1)
        _ = os .system("clear")

    







async def loop():
    links = clipboard.parseLinksFromClipboard()
    if not links:
        print("links not detected")
        return 1

    downloads = []
    tasks = []

    for link in links:
        newDownload = Download(link,int(threads))
        downloads.append(newDownload)
        task=asyncio.create_task(newDownload.run())
        tasks.append(task)
    status_task=asyncio.create_task(print_status(downloads))
    tasks.append(status_task)
    _=await asyncio.gather(*tasks)

_=asyncio.run(loop())






