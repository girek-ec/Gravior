/* GRAVIOR | Vista previa local; no sube archivos hasta guardar. */
(function () {
    'use strict';
    function init() {
        const editor = document.getElementById('grv-crop-editor');
        if (!editor) return;
        const get = (name) => document.getElementById('id_' + name);
        const prefixes = (editor.dataset.prefixes || 'team,contact').split(',');
        const ranges = prefixes.map(prefix => ({
            prefix, x:get(prefix+'_focus_x'), y:get(prefix+'_focus_y'), zoom:get(prefix+'_zoom'), img:editor.querySelector('[data-crop="'+prefix+'"]')
        }));
        if (ranges.some(r => !r.x || !r.y || !r.zoom || !r.img)) return;
        const sources = {master: {input:get(editor.dataset.masterInput || 'photo'), saved:editor.dataset.master, url:''}, alternative:{input:get('contact_photo'), saved:editor.dataset.alternative, url:''}};
        const useAlternative = get('contact_use_separate_photo');
        function updateSource(s) {
            if (s.url) URL.revokeObjectURL(s.url);
            s.url = s.input && s.input.files && s.input.files[0] ? URL.createObjectURL(s.input.files[0]) : '';
        }
        function source(s) {
            const cleared = s.input && document.getElementById(s.input.name+'-clear_id');
            return s.url || (cleared && cleared.checked ? '' : s.saved);
        }
        function render() {
            const master = source(sources.master), alternate = source(sources.alternative);
            const horizontal = useAlternative && useAlternative.checked && alternate ? alternate : master || alternate;
            ranges.forEach(r => {
                const src = r.prefix === 'contact' ? horizontal : master;
                const fallback = editor.dataset[r.prefix + 'Default'];
                if (r.img.getAttribute('src') !== (src || fallback)) r.img.setAttribute('src', src || fallback);
                const pos = src ? r.x.value+'% '+r.y.value+'%' : '50% 50%';
                r.img.style.objectPosition = pos;
                r.img.style.transformOrigin = pos;
                r.img.style.transform = 'scale('+(src ? Number(r.zoom.value)/100 : 1)+')';
                [r.x,r.y,r.zoom].forEach(i => {i._grvOutput.textContent=i.value+'%';});
            });
        }
        ranges.forEach(r => {
            [r.x,r.y,r.zoom].forEach(input => {
                const output=document.createElement('output');output.className='grv-crop-value';output.htmlFor=input.id;
                input.insertAdjacentElement('afterend',output);input._grvOutput=output;
                input.addEventListener('input',render);
            });
            editor.querySelector('[data-reset="'+r.prefix+'"]').addEventListener('click',()=>{r.x.value=50;r.y.value=50;r.zoom.value=100;render();});
        });
        Object.values(sources).forEach(s => {
            if (!s.input) return;
            s.input.addEventListener('change',()=>{updateSource(s);render();});
            const clear=document.getElementById(s.input.name+'-clear_id');if(clear) clear.addEventListener('change',render);
            updateSource(s);
        });
        if(useAlternative) useAlternative.addEventListener('change',render);
        render();
        window.addEventListener('pagehide',()=>Object.values(sources).forEach(s=>{if(s.url) URL.revokeObjectURL(s.url); }));
    }
    if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init);else init();
})();
