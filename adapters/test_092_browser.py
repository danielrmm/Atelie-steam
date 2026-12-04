"""Headless HTML acceptance, invoked explicitly by regression.py --browser."""
import os
import shutil
import tempfile
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
from project_continuity import viewer_page


def main():
    with tempfile.TemporaryDirectory() as temp:
        preview=Path(temp)/'preview.png';Image.new('RGB',(920,540),'white').save(preview)
        source=viewer_page('Projeto de consulta — revisão R001','cad/montagem.step',preview,'Estudo sintético de layout; não é teste de iPad físico.')
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or None,headless=True,args=['--no-sandbox'])
            for js in (False,True):
                for width in (390,834,1200):
                    page=browser.new_page(viewport=dict(width=width,height=1210),java_script_enabled=js)
                    requests=[];page.on('request',lambda req:requests.append(req.url));page.set_content(source)
                    assert page.locator('img').evaluate('(img)=>img.complete&&img.naturalWidth>0')
                    assert page.locator('script').count()==0
                    assert page.locator('a[href="cad/montagem.step"]').count()==1
                    assert page.locator('a[href="https://app.webcad.ca/"]').get_attribute('rel')=='noopener noreferrer'
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    assert not requests,requests
                    page.close()
            browser.close()
    print('Consulta STEP: seis layouts com/sem JavaScript, imagem embutida e nenhuma requisição externa.')


if __name__=='__main__':main()
