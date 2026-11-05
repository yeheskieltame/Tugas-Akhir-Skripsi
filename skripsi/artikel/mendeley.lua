-- Sitasi Mendeley: jalankan SETELAH --citeproc. Tiap sitasi jadi field Word "ADDIN CSL_CITATION {json}" dan
-- daftar pustaka jadi field "ADDIN Mendeley Bibliography CSL_BIBLIOGRAPHY" (format plugin Mendeley Desktop,
-- sama dengan docx buatan Mendeley). Mendeley Cite mengonversinya sekali saat dokumen dibuka.
-- Metadata (itemData) diambil apa adanya dari referensi/referensi.json, sumber yang sama dengan impor Mendeley.
local here = (PANDOC_SCRIPT_FILE or ''):match('(.*/)') or ''   -- referensi.json di samping skrip ini (dipakai artikel dan skripsi)
local f = assert(io.open(here .. 'referensi/referensi.json')); local refs = {}
for _, it in ipairs(pandoc.json.decode(f:read('a'), false)) do refs[it.id] = it end
f:close()

local function esc(s) return (s:gsub('&', '&amp;'):gsub('<', '&lt;'):gsub('>', '&gt;')) end
local function r(x) return '<w:r>' .. x .. '</w:r>' end
-- id dokumen asli di pustaka Mendeley (ditulis mendeley_sync.py) agar sitasi tertaut tepat ke dokumen di pustaka
local ids = {}
local fi = io.open(here .. 'referensi/mendeley_ids.json')
if fi then ids = pandoc.json.decode(fi:read('a'), false); fi:close() end
local function uuid(k)  -- id Mendeley bila sudah disinkronkan; selain itu uuid tetap dari kunci
  if ids[k] then return ids[k] end
  local h = pandoc.utils.sha1(k)
  return h:sub(1, 8) .. '-' .. h:sub(9, 12) .. '-' .. h:sub(13, 16) .. '-' .. h:sub(17, 20) .. '-' .. h:sub(21, 32)
end
local BEGIN = r('<w:fldChar w:fldCharType="begin" w:fldLock="1"/>')
local SEP, END = r('<w:fldChar w:fldCharType="separate"/>'), r('<w:fldChar w:fldCharType="end"/>')
local function instr(t) return r('<w:instrText xml:space="preserve">' .. esc(t) .. '</w:instrText>') end

function Cite(c)
  local text, items, suppress = pandoc.utils.stringify(c.content), {}, false
  for i, ct in ipairs(c.citations) do
    local data = {}
    for k, v in pairs(assert(refs[ct.id], 'tidak ada di referensi.json: ' .. ct.id)) do data[k] = v end
    data.id = 'ITEM-' .. i
    local item = { id = data.id, itemData = data, uris = { 'http://www.mendeley.com/documents/?uuid=' .. uuid(ct.id) } }
    if ct.mode == 'SuppressAuthor' then item['suppress-author'] = true; suppress = true end
    items[i] = item
  end
  local m = { formattedCitation = text, plainTextFormattedCitation = text, previouslyFormattedCitation = text }
  if suppress then m.manualFormatting = text end  -- sitasi naratif "Nama (Tahun)": Mendeley mempertahankan "(Tahun)""
  local json = pandoc.json.encode({ citationItems = items, mendeley = m, properties = { noteIndex = 0 },
    schema = 'https://github.com/citation-style-language/schema/raw/master/csl-citation.json' })
  return pandoc.RawInline('openxml', BEGIN .. instr('ADDIN CSL_CITATION ' .. json) .. SEP
    .. r('<w:rPr><w:noProof/></w:rPr><w:t xml:space="preserve">' .. esc(text) .. '</w:t>') .. END)
end

function Div(d)
  if d.identifier ~= 'refs' or #d.content == 0 then return end
  local first, last = d.content[1].content[1], d.content[#d.content].content[1]
  first.content:insert(1, pandoc.RawInline('openxml', BEGIN .. instr('ADDIN Mendeley Bibliography CSL_BIBLIOGRAPHY ') .. SEP))
  last.content:insert(pandoc.RawInline('openxml', END))
  return d
end
