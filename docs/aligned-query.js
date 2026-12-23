'use strict';
// Browser implementation of the Python AlignedQuery contract.
(function(root) {
  function parse(expression) {
    const atom = '([^,\\[\\]\\s]+)';
    const grammar = new RegExp('^\\s*RU\\s*\\[\\s*'+atom+'\\s*,\\s*'+atom+'\\s*,\\s*'+atom+'\\s*\\]\\s*<->\\s*KO\\s*\\[\\s*'+atom+'\\s*,\\s*'+atom+'\\s*\\]\\s*$','u');
    const m = grammar.exec(expression);
    if (!m) throw Error('Неверный синтаксис. Пример: RU[книга,NOUN,Acc] <-> KO[을,JKO]');
    const [lemma,upos,caseTag,morph,tag] = m.slice(1);
    return {lemma,upos,caseTag,morph,tag};
  }
  const eq = (wanted,actual) => wanted==='*' || wanted===actual;
  function matches(record, query) {
    if (!record?.alignment?.length) return false;
    const ru = new Map((record.ru?.tokens || []).map(x=>[x.id,x]));
    const ko = new Map((record.ko?.words || []).map(x=>[x.id,x]));
    let found = false;
    for (const link of record.alignment) {
      const r = link.target_token_ids.map(id=>ru.get(id));
      const k = link.source_word_ids.map(id=>ko.get(id));
      if (r.some(x=>!x)||k.some(x=>!x)) throw Error('Повреждённые ссылки в разметке.');
      if (r.some(t=>eq(query.lemma,t.lemma)&&eq(query.upos,t.upos)&&eq(query.caseTag,t.feats?.Case))
          && k.some(w=>(query.morph==='*'&&query.tag==='*')||(w.morphemes||[]).some(t=>eq(query.morph,t.form)&&eq(query.tag,t.tag)))) found = true;
    }
    return found;
  }
  const api = {parse,matches};
  if (typeof module!=='undefined'&&module.exports) module.exports=api;
  else root.AlignedQuery=api;
})(globalThis);
