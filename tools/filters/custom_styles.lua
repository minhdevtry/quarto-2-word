-- ==============================================================================
-- custom_styles.lua - Pandoc Lua Filter for Standardized OpenXML AST Conversion
--
-- Tầng 3 (Pandoc AST Layer):
-- Can thiệp trực tiếp vào Pandoc AST trước khi xuất sang OpenXML (DOCX).
-- 1. Chuẩn hóa Divs: Nhận diện Quarto callouts (.callout-*), pedagogical box classes
--    (.box-theory, .question-card, .box-warning) và ánh xạ sang thuộc tính custom-style.
-- 2. Chuẩn hóa Spans: Nhận diện color classes (.red-text, .green-text) và inline CSS
--    style (color: #FF0000) rồi gán custom-style tương ứng.
-- 3. Chuẩn hóa Tables: Tự động tạo cấu trúc OpenXML table với <w:cantSplit/> cho mọi
--    hàng và <w:tblHeader/> cho hàng tiêu đề, định dạng Booktabs xuất bản.
-- ==============================================================================

local function escape_xml(s)
  if not s then return "" end
  s = tostring(s)
  s = s:gsub("&", "&amp;")
  s = s:gsub("<", "&lt;")
  s = s:gsub(">", "&gt;")
  s = s:gsub('"', "&quot;")
  s = s:gsub("'", "&apos;")
  return s
end

local function has_class(el, target_class)
  if not el or not el.classes then return false end
  for _, c in ipairs(el.classes) do
    if c == target_class then
      return true
    end
  end
  return false
end

-- ------------------------------------------------------------------------------
-- 1. DIV FILTER: Callouts, Pedagogical Boxes, Custom Paragraph Styles
-- ------------------------------------------------------------------------------

local DIV_CLASS_STYLE_MAP = {
  -- Quarto Callout boxes
  ["callout-note"]      = "TheoryBox",
  ["callout-tip"]       = "TipBox",
  ["callout-warning"]   = "WarningBox",
  ["callout-important"] = "ImportantBox",
  ["callout-caution"]   = "CautionBox",

  -- Pedagogical & Theme Box Classes
  ["box-theory"]        = "TheoryBox",
  ["theory-box"]        = "TheoryBox",
  ["box-note"]          = "NoteBox",
  ["note-box"]          = "NoteBox",
  ["box-tip"]           = "TipBox",
  ["tip-box"]           = "TipBox",
  ["box-warning"]       = "WarningBox",
  ["warning-box"]       = "WarningBox",
  ["box-example"]       = "ExampleBox",
  ["example-box"]       = "ExampleBox",
  ["box-summary"]       = "SummaryBox",
  ["summary-box"]       = "SummaryBox",
  ["question-card"]     = "QuestionCard",
  ["card-question"]     = "QuestionCard",
  ["box-question"]      = "QuestionCard",
  ["question-box"]      = "QuestionCard",
  ["booktabs-table"]    = "BooktabsTable",

  -- Typographic & Layout classes
  ["lead"]              = "Lead",
  ["abstract"]          = "Abstract",
  ["compact"]           = "Compact",
}

function Div(el)
  -- 1. Preserve explicit custom-style attribute if already set
  if el.attributes["custom-style"] and el.attributes["custom-style"] ~= "" then
    return el
  end

  -- 2. Check for class prefixed with 'custom-style-' (e.g. .custom-style-MyStyle)
  for _, c in ipairs(el.classes) do
    local custom_name = c:match("^custom%-style%-(.+)$")
    if custom_name then
      el.attributes["custom-style"] = custom_name
      return el
    end
  end

  -- 3. Check mapped classes
  for _, c in ipairs(el.classes) do
    if DIV_CLASS_STYLE_MAP[c] then
      el.attributes["custom-style"] = DIV_CLASS_STYLE_MAP[c]
      return el
    end
  end

  -- 4. Check if class itself matches known PascalCase style names
  local known_styles = {
    "TheoryBox", "QuestionCard", "TipBox", "WarningBox", "NoteBox",
    "ImportantBox", "CautionBox", "ExampleBox", "SummaryBox", "Lead",
    "Compact", "Abstract", "Title", "Subtitle", "Author", "Date"
  }
  for _, c in ipairs(el.classes) do
    for _, s in ipairs(known_styles) do
      if c == s then
        el.attributes["custom-style"] = s
        return el
      end
    end
  end

  return el
end

-- ------------------------------------------------------------------------------
-- 2. SPAN FILTER: Text Colors, Highlights, Inline Character Styles
-- ------------------------------------------------------------------------------

local SPAN_CLASS_STYLE_MAP = {
  -- Red variations
  ["red"]         = "RedText",
  ["red-text"]    = "RedText",
  ["text-red"]    = "RedText",
  ["bold-red"]    = "RedText",

  -- Green variations
  ["green"]       = "GreenText",
  ["green-text"]  = "GreenText",
  ["text-green"]  = "GreenText",

  -- Blue variations
  ["blue"]        = "BlueText",
  ["blue-text"]   = "BlueText",
  ["text-blue"]   = "BlueText",

  -- Yellow variations
  ["yellow"]      = "YellowText",
  ["yellow-text"] = "YellowText",
  ["text-yellow"] = "YellowText",

  -- Orange variations
  ["orange"]      = "OrangeText",
  ["orange-text"] = "OrangeText",
  ["text-orange"] = "OrangeText",

  -- Gray / muted variations
  ["gray"]        = "MutedText",
  ["gray-text"]   = "MutedText",
  ["text-gray"]   = "MutedText",
  ["muted"]       = "MutedText",

  -- Highlight & badges
  ["highlight"]   = "Highlight",
  ["mark"]        = "Highlight",
  ["badge"]       = "Badge",
  ["small-caps"]  = "SmallCaps",
  ["smallcaps"]   = "SmallCaps",
  ["lead-text"]   = "LeadText",
}

function Span(el)
  -- 1. Preserve explicit custom-style attribute if already set
  if el.attributes["custom-style"] and el.attributes["custom-style"] ~= "" then
    return el
  end

  -- 2. Check for class prefixed with 'custom-style-'
  for _, c in ipairs(el.classes) do
    local custom_name = c:match("^custom%-style%-(.+)$")
    if custom_name then
      el.attributes["custom-style"] = custom_name
      return el
    end
  end

  -- 3. Check mapped span classes
  for _, c in ipairs(el.classes) do
    if SPAN_CLASS_STYLE_MAP[c] then
      el.attributes["custom-style"] = SPAN_CLASS_STYLE_MAP[c]
      return el
    end
  end

  -- 4. Parse inline CSS style attribute (e.g. style="color: #FF0000;")
  local css = el.attributes["style"]
  if css then
    local css_upper = css:upper()
    if css_upper:find("#FF0000") or css_upper:find("COLOR:%s*RED") or css_upper:find("RGB%(255,%s*0,%s*0%)") then
      el.attributes["custom-style"] = "RedText"
      return el
    elseif css_upper:find("#008000") or css_upper:find("#00FF00") or css_upper:find("COLOR:%s*GREEN") or css_upper:find("RGB%(0,%s*128,%s*0%)") then
      el.attributes["custom-style"] = "GreenText"
      return el
    elseif css_upper:find("#0070C0") or css_upper:find("#0D87D3") or css_upper:find("#0000FF") or css_upper:find("#0000CC") or css_upper:find("COLOR:%s*BLUE") then
      el.attributes["custom-style"] = "BlueText"
      return el
    elseif css_upper:find("#FF6600") or css_upper:find("#FFA500") or css_upper:find("COLOR:%s*ORANGE") then
      el.attributes["custom-style"] = "OrangeText"
      return el
    elseif css_upper:find("BACKGROUND%-COLOR") or css_upper:find("COLOR:%s*YELLOW") then
      el.attributes["custom-style"] = "Highlight"
      return el
    end
  end

  return el
end

-- ------------------------------------------------------------------------------
-- 3. TABLE FILTER: OpenXML cantSplit, tblHeader, Booktabs Layout Serialization
-- ------------------------------------------------------------------------------

local function inlines_to_openxml_runs(inlines, rPr_extra)
  rPr_extra = rPr_extra or ""
  local xml_parts = {}

  for _, el in ipairs(inlines) do
    if el.t == "Str" then
      table.insert(xml_parts, string.format('<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>', rPr_extra, escape_xml(el.text)))
    elseif el.t == "Space" or el.t == "SoftBreak" then
      table.insert(xml_parts, string.format('<w:r>%s<w:t xml:space="preserve"> </w:t></w:r>', rPr_extra))
    elseif el.t == "LineBreak" then
      table.insert(xml_parts, string.format('<w:r>%s<w:br/></w:r>', rPr_extra))
    elseif el.t == "Strong" then
      local b_extra = rPr_extra .. "<w:b/>"
      table.insert(xml_parts, inlines_to_openxml_runs(el.content, b_extra))
    elseif el.t == "Emph" then
      local i_extra = rPr_extra .. "<w:i/>"
      table.insert(xml_parts, inlines_to_openxml_runs(el.content, i_extra))
    elseif el.t == "Strikeout" then
      local s_extra = rPr_extra .. "<w:strike/>"
      table.insert(xml_parts, inlines_to_openxml_runs(el.content, s_extra))
    elseif el.t == "SmallCaps" then
      local sc_extra = rPr_extra .. "<w:smallCaps/>"
      table.insert(xml_parts, inlines_to_openxml_runs(el.content, sc_extra))
    elseif el.t == "Superscript" then
      local sup_extra = rPr_extra .. '<w:vertAlign w:val="superscript"/>'
      table.insert(xml_parts, inlines_to_openxml_runs(el.content, sup_extra))
    elseif el.t == "Subscript" then
      local sub_extra = rPr_extra .. '<w:vertAlign w:val="subscript"/>'
      table.insert(xml_parts, inlines_to_openxml_runs(el.content, sub_extra))
    elseif el.t == "Code" then
      local code_extra = rPr_extra .. '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>'
      table.insert(xml_parts, string.format('<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>', code_extra, escape_xml(el.text)))
    elseif el.t == "Span" then
      local span_extra = rPr_extra
      if has_class(el, "red-text") or has_class(el, "red") then
        span_extra = span_extra .. '<w:color w:val="FF0000"/>'
      elseif has_class(el, "green-text") or has_class(el, "green") then
        span_extra = span_extra .. '<w:color w:val="008000"/>'
      elseif has_class(el, "blue-text") or has_class(el, "blue") then
        span_extra = span_extra .. '<w:color w:val="0D87D3"/>'
      end
      table.insert(xml_parts, inlines_to_openxml_runs(el.content, span_extra))
    else
      local txt = pandoc.utils.stringify(el)
      table.insert(xml_parts, string.format('<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>', rPr_extra, escape_xml(txt)))
    end
  end

  return table.concat(xml_parts)
end

local function cell_block_to_openxml(block, align_val, is_header)
  local jc = "left"
  if align_val == "AlignRight" or align_val == "right" then
    jc = "right"
  elseif align_val == "AlignCenter" or align_val == "center" then
    jc = "center"
  end

  local inlines = {}
  if block.t == "Plain" or block.t == "Para" then
    inlines = block.content
  else
    inlines = { pandoc.Str(pandoc.utils.stringify(block)) }
  end

  local rPr_extra = is_header and "<w:b/>" or ""
  local runs_xml = inlines_to_openxml_runs(inlines, rPr_extra)
  return string.format('<w:p><w:pPr><w:jc w:val="%s"/><w:spacing w:before="40" w:after="40" w:line="240" w:lineRule="auto"/></w:pPr>%s</w:p>', jc, runs_xml)
end

function Table(tbl)
  local num_cols = #tbl.colspecs
  if num_cols == 0 then
    return tbl
  end

  -- Determine width (Default A4: 9070 dxa; HW sheet: 9600 dxa)
  local total_w = 9070
  if has_class(tbl, "homework-table") or has_class(tbl, "sheet-table") then
    total_w = 9600
  end
  if tbl.attributes["width"] then
    local custom_w = tonumber(tbl.attributes["width"])
    if custom_w and custom_w > 0 then
      total_w = custom_w
    end
  end

  local col_w = math.floor(total_w / num_cols)

  local xml = {}
  table.insert(xml, '<w:tbl>')

  -- Table Properties
  table.insert(xml, '<w:tblPr>')
  table.insert(xml, string.format('<w:tblW w:w="%d" w:type="dxa"/>', total_w))
  table.insert(xml, '<w:jc w:val="center"/>')
  table.insert(xml, '<w:tblCellMar><w:top w:w="80" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/><w:left w:w="40" w:type="dxa"/><w:right w:w="40" w:type="dxa"/></w:tblCellMar>')

  -- Border configuration (Default Booktabs)
  if has_class(tbl, "grid-borders") or has_class(tbl, "table-bordered") then
    table.insert(xml, '<w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/><w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/><w:left w:val="single" w:sz="8" w:space="0" w:color="000000"/><w:right w:val="single" w:sz="8" w:space="0" w:color="000000"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/></w:tblBorders>')
  else
    table.insert(xml, '<w:tblBorders><w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/><w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/><w:left w:val="none"/><w:right w:val="none"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="E5E7EB"/><w:insideV w:val="none"/></w:tblBorders>')
  end
  table.insert(xml, '</w:tblPr>')

  -- Table Grid
  table.insert(xml, '<w:tblGrid>')
  for i = 1, num_cols do
    table.insert(xml, string.format('<w:gridCol w:w="%d"/>', col_w))
  end
  table.insert(xml, '</w:tblGrid>')

  -- Header Rows: cantSplit + tblHeader + F9FAFB background
  if tbl.head and #tbl.head.rows > 0 then
    for _, row in ipairs(tbl.head.rows) do
      table.insert(xml, '<w:tr>')
      table.insert(xml, '<w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>')
      for c_idx, cell in ipairs(row.cells) do
        local cell_align = tbl.colspecs[c_idx] and tbl.colspecs[c_idx][1] or "AlignCenter"
        table.insert(xml, string.format('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="F9FAFB"/></w:tcPr>', col_w))
        if #cell.contents == 0 then
          table.insert(xml, '<w:p/>')
        else
          for _, blk in ipairs(cell.contents) do
            table.insert(xml, cell_block_to_openxml(blk, cell_align, true))
          end
        end
        table.insert(xml, '</w:tc>')
      end
      table.insert(xml, '</w:tr>')
    end
  end

  -- Body Rows: cantSplit on every row
  for _, body in ipairs(tbl.bodies) do
    for _, row in ipairs(body.body) do
      table.insert(xml, '<w:tr>')
      table.insert(xml, '<w:trPr><w:cantSplit/></w:trPr>')
      for c_idx, cell in ipairs(row.cells) do
        local cell_align = (c_idx == 1 and num_cols > 1) and "left" or (tbl.colspecs[c_idx] and tbl.colspecs[c_idx][1] or "center")
        table.insert(xml, string.format('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/></w:tcPr>', col_w))
        if #cell.contents == 0 then
          table.insert(xml, '<w:p/>')
        else
          for _, blk in ipairs(cell.contents) do
            table.insert(xml, cell_block_to_openxml(blk, cell_align, false))
          end
        end
        table.insert(xml, '</w:tc>')
      end
      table.insert(xml, '</w:tr>')
    end
  end

  -- Footer Rows (if any): cantSplit
  if tbl.foot and #tbl.foot.rows > 0 then
    for _, row in ipairs(tbl.foot.rows) do
      table.insert(xml, '<w:tr>')
      table.insert(xml, '<w:trPr><w:cantSplit/></w:trPr>')
      for c_idx, cell in ipairs(row.cells) do
        local cell_align = tbl.colspecs[c_idx] and tbl.colspecs[c_idx][1] or "AlignCenter"
        table.insert(xml, string.format('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/></w:tcPr>', col_w))
        if #cell.contents == 0 then
          table.insert(xml, '<w:p/>')
        else
          for _, blk in ipairs(cell.contents) do
            table.insert(xml, cell_block_to_openxml(blk, cell_align, false))
          end
        end
        table.insert(xml, '</w:tc>')
      end
      table.insert(xml, '</w:tr>')
    end
  end

  table.insert(xml, '</w:tbl>')
  return pandoc.RawBlock('openxml', table.concat(xml))
end
