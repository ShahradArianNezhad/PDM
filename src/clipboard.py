import subprocess

def _get_clipboard_html():
    try:
        return subprocess.check_output(
            ["wl-paste","-t","text/html"],
            stderr=subprocess.DEVNULL
        ).decode("utf-8")
    except subprocess.CalledProcessError:
        return None


def _parse_links_from_html(html:str):
    htmlList =html.split("\n")
    links:list[str]=list()
    for text in htmlList:
        hrefPos=text.find("href=\"")
        endLinkPos = text.find("\">")
        if hrefPos!=-1:
            links.append(text[hrefPos+6:endLinkPos])
    return links

def parseLinksFromClipboard():
    html = _get_clipboard_html()
    if html:
        return _parse_links_from_html(html)
    else:
        return None





