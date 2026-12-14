() => {
  // Lê o JSON embutido na página do post (script[type="application/json"]): a api/v1 do IG não serve mais.
  // Devolve meta (curtidas, comentários, legenda) e, por card, a imagem de maior largura e o vídeo (se o card for vídeo).
  const COD = '__CODIGO__';
  const out = []; let meta = {};
  document.querySelectorAll('script[type="application/json"]').forEach(s => {
    const t = s.textContent; if (!t.includes('carousel_media')) return;
    try {
      const walk = o => {
        if (!o || typeof o !== 'object') return;
        if (o.code === COD && o.carousel_media) {
          if (out.length) return;
          meta = {user: o.user && o.user.username, likes: o.like_count, comments: o.comment_count,
                  caption: o.caption && o.caption.text, taken: o.taken_at, n: o.carousel_media.length};
          o.carousel_media.forEach(m => {
            const c = (m.image_versions2 && m.image_versions2.candidates) || [];
            const b = c.slice().sort((a, b) => b.width - a.width)[0];
            const v = (m.video_versions || [])[0];
            out.push({w: b && b.width, h: b && b.height, url: b && b.url, type: m.media_type,
                      alt: m.accessibility_caption || '', video: v ? v.url : null, dur: m.video_duration || null});
          });
          return;
        }
        for (const k in o) walk(o[k]);
      };
      walk(JSON.parse(t));
    } catch (e) {}
  });
  return JSON.stringify({meta, out});
}
