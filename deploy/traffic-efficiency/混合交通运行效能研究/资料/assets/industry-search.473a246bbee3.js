const input = document.querySelector('#industry-q');
const query = new URLSearchParams(location.search).get('q')?.trim().slice(0,120) || '';
input.value = query;
const normalize = s => s.normalize('NFKC').toLowerCase().replace(/\s+/g,'');
const terms = query.split(/\s+/).map(normalize).filter(Boolean);
if (terms.length) {
  const matches = researchRows.filter(([,group,,row]) => {
    const text = normalize(group+' '+row);
    return terms.every(t => text.includes(t));
  });
  const escaping = /[.*+?^$()|[\]\\]/g;
  const pattern = new RegExp('('+terms.map(t=>t.replace(escaping,'\\$&')).join('|')+')','ig');
  const node = document.createDocumentFragment();
  document.querySelector('#matches').textContent = matches.length ? '找到 '+matches.length+' 条记录' : '未找到匹配记录。可缩短关键词或按下方目录查阅。';
  for (const [area,group,url,text] of matches) {
    const a = document.createElement('a');
    a.href = url;
    const label = document.createElement('b');
    label.textContent = (area==='av'?'智驾':'网联')+'　/　'+group;
    a.append(label);
    text.split(pattern).forEach((part,n) => {
      if (n%2===0) a.append(part);
      else {
        const m = document.createElement('mark');
        m.textContent = part;
        a.append(m);
      }
    });
    node.append(a);
  }
  document.querySelector('#results').append(node);
}
