import httpx
import time
from types import CoroutineType
import asyncio
import os
import anyio

class Download:

    def __init__(self,url:str,threads:int,client:httpx.AsyncClient|None=None):
        self.url:str=url
        self.status:str = "none"
        self.headers:httpx.Headers=httpx.Headers() 
        self.downloads:dict[str, dict[str, str]] = dict()
        self.part_files:list[str]=list()
        self.tasks:list[CoroutineType[None, None, None]] = []
        self.file_name:str =self.url.split('/')[-1]
        if('?' in self.file_name):self.file_name=self.file_name.split("?")[0]
        self.threads:int=threads

        if(not client) : self.client:httpx.AsyncClient=httpx.AsyncClient(http2=True)
        else:self.client=client

        self.max_retry_attemps:int=10



    async def _setup(self):
        self.url = await self._handle_redirects()
        self.headers = await self._get_headers()

    #CHANGE
    async def _single_download(self):
            async with self.client.stream('GET',self.url) as res:
                    total = int(self.headers["Content-Length"])

                    with open("results.rar","wb") as file:
                        time_old = time.time()
                        downloaded_old = 0
                        async for chunk in res.aiter_bytes(chunk_size=100*1024):
                            time_now=time.time()
                            downloaded =res.num_bytes_downloaded 

                            speed=(downloaded-downloaded_old)/(time_now-time_old)
                            if time_now - time_old >= 1:
                                _=os.system("clear")
                                print(f"{speed/1024:.2f} KB/s")
                                print(f"{((downloaded/total)*100)}%")
                                time_old = time_now
                            _=file.write(chunk)
                            downloaded_old = res.num_bytes_downloaded


    async def _download_range(self,range_bytes:str):
            downloaded=0
            time_now=time.time()
            time_then=time.time()
            header = {"Range":f"bytes={range_bytes}"}
            attempts=0

            try:
                async with self.client.stream('GET',self.url,headers=header) as res:
                        with open(f"../temp/{self.file_name}.part{range_bytes}","wb") as file:
                                async for chunk in res.aiter_raw(chunk_size=100*1024):
                                    _=file.write(chunk)
                                    time_now=time.time()
                                    downloaded+=len(chunk)
                                    self.downloads[range_bytes]={"downloaded":f"{downloaded}","speed":f"{(len(chunk)/(time_now-time_then))//1024}KB/s"}
                                    time_then = time.time()
                self.status="downloading"
            except:
                while(attempts!=self.max_retry_attemps):
                    if(await self._resume_download(range_bytes)=="DONE"):
                        self.status="DONE"
                        break
                    self.status = "retrying"
                    attempts+=1
                    continue
                else:self.status="FAIL"

    async def _resume_download(self,original_range_bytes:str): 
            start=int(original_range_bytes.split('-')[0])
            end=int(original_range_bytes.split('-')[1])
            downloaded=0
            time_now=time.time()
            time_then=time.time()
            file_size = os.path.getsize(f"../temp/{self.file_name}.part{original_range_bytes}")
            start +=file_size
            downloaded+=file_size
            header = {"Range":f"bytes={start}-{end}"}
            try:
                async with self.client.stream('GET',self.url,headers=header) as res:
                        with open(f"../temp/{self.file_name}.part{original_range_bytes}","ab") as file:
                                async for chunk in res.aiter_raw(chunk_size=100*1024):
                                        _=file.write(chunk)
                                        time_now=time.time()
                                        downloaded+=len(chunk)
                                        self.downloads[original_range_bytes]={"downloaded":f"{downloaded}","speed":f"{(len(chunk)/(time_now-time_then))//1024}KB/s"}
                                        time_then = time.time()
                self.status="downloading"
            except :
                self.status="retrying"
                await asyncio.sleep(0.25)
                return "FAIL"
            else:
                self.status="DONE"
                return "DONE"


                            
                            
    async def _check_redirect(self,url:str):
        while True:
            try:response = await self.client.head(url)
            except httpx.ConnectTimeout:continue
            else:break

        if(response.status_code) in [301,302]:
            return response.headers["location"]
        else:
            return None

    async def _get_headers(self):
        while True:
            try:response = await self.client.head(self.url)
            except httpx.ConnectTimeout:continue
            else:return response.headers

    async def _handle_ranged_downloads(self):
            size = int(self.headers["Content-Length"])
            part_size = size//self.threads

            for i in range(self.threads):
                start = i * part_size
                end = (i + 1) * part_size - 1 if i != self.threads - 1 else size - 1
                self.tasks.append(self._download_range(f"{start}-{end}"))
                self.part_files.append(f"../temp/{self.file_name}.part{start}-{end}")
            _=await asyncio.gather(*(self.tasks))
            return self.part_files

    async def _handle_redirects(self):
            oldurl = self.url
            newurl = await self._check_redirect(self.url)
            while(newurl!=None):
                oldurl = newurl
                newurl = await self._check_redirect(newurl)
            return oldurl

    def _merge_files(self):
            with open(f"../dest/{self.file_name}","wb") as outfile:
                for part_file in self.part_files:
                    with open(part_file,"rb") as infile:
                        _=outfile.write(infile.read())

    async def get_status(self):
        if self.status == "retrying":
            print(f"{self.file_name} : retrying...")
        elif self.status == "failed":
            print(f"{self.file_name} : failed")
        elif self.status == "DONE":
            print(f"{self.file_name} : finished")
        else:

            try:
                size = int(self.headers["Content-Length"])
            except:
                return 0
            total_speed=0
            total_downloaded=0
            for _,value in self.downloads.items():
                total_speed+=float(value["speed"][0:-4])
                total_downloaded += int(value["downloaded"])
            print(f"{self.file_name} : {total_speed}KB/s,{(total_downloaded/size)*100:.2f}%")

            

    async def _start(self):
        #_=asyncio.create_task(self._get_status())
        self.part_files=await self._handle_ranged_downloads()
        self._merge_files()

    async def run(self):
        await self._setup()
        await asyncio.create_task(self._start())

