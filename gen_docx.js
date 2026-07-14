const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  Header, Footer, AlignmentType, LevelFormat, HeadingLevel,
  BorderStyle, WidthType, ShadingType, PageNumber, PageBreak,
  PageOrientation
} = require("docx");

// Colors
const PRIMARY = "2F5496";
const PRIMARY_LIGHT = "D5E8F0";
const TEXT = "1a1a2e";
const MUTED = "6c757d";
const BORDER_COLOR = "CCCCCC";
const BG_LIGHT = "F5F7FA";

const border = { style: BorderStyle.SINGLE, size: 1, color: BORDER_COLOR };
const borders = { top: border, bottom: border, left: border, right: border };

function heading(text, level) {
  return new Paragraph({
    heading: level,
    spacing: { before: 300, after: 160 },
    children: [new TextRun({ text, bold: true, color: PRIMARY })]
  });
}

function body(text, opts = {}) {
  return new Paragraph({
    spacing: { after: 120, line: 360 },
    ...opts,
    children: [new TextRun({ text, size: 22, color: TEXT })]
  });
}

function bulletItem(text) {
  return new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { after: 80, line: 340 },
    children: [new TextRun({ text, size: 22, color: TEXT })]
  });
}

function numberedItem(text) {
  return new Paragraph({
    numbering: { reference: "numbers", level: 0 },
    spacing: { after: 80, line: 340 },
    children: [new TextRun({ text, size: 22, color: TEXT })]
  });
}

function cell(text, opts = {}) {
  return new TableCell({
    borders,
    width: { size: opts.width || 4680, type: WidthType.DXA },
    shading: opts.fill ? { fill: opts.fill, type: ShadingType.CLEAR } : undefined,
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    children: [new Paragraph({
      alignment: opts.align || AlignmentType.LEFT,
      children: [new TextRun({ text, size: 20, bold: opts.bold || false, color: opts.color || TEXT })]
    })]
  });
}

function makeTable(headers, rows, colWidths) {
  const totalWidth = colWidths.reduce((a, b) => a + b, 0);
  return new Table({
    width: { size: totalWidth, type: WidthType.DXA },
    columnWidths: colWidths,
    rows: [
      new TableRow({
        children: headers.map((h, i) => cell(h, { width: colWidths[i], fill: PRIMARY_LIGHT, bold: true }))
      }),
      ...rows.map(row => new TableRow({
        children: row.map((v, i) => cell(v, { width: colWidths[i] }))
      }))
    ]
  });
}

// ========== Document Content ==========

const doc = new Document({
  styles: {
    default: { document: { run: { font: "Microsoft YaHei", size: 22, color: TEXT } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 32, bold: true, font: "Microsoft YaHei", color: PRIMARY },
        paragraph: { spacing: { before: 360, after: 200 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, font: "Microsoft YaHei", color: PRIMARY },
        paragraph: { spacing: { before: 280, after: 160 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 24, bold: true, font: "Microsoft YaHei", color: TEXT },
        paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 2 } },
    ]
  },
  numbering: {
    config: [
      { reference: "bullets",
        levels: [{ level: 0, format: LevelFormat.BULLET, text: "\u2022", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "numbers",
        levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "numbers2",
        levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "numbers3",
        levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ]
  },
  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 }, // A4
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 }
      }
    },
    headers: {
      default: new Header({
        children: [new Paragraph({
          alignment: AlignmentType.RIGHT,
          border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: PRIMARY, space: 4 } },
          children: [new TextRun({ text: "\u519C\u836F\u767B\u8BB0\u6570\u636E\u68C0\u7D22\u5206\u6790\u5E73\u53F0 \u00B7 \u4F7F\u7528\u8BF4\u660E", size: 18, color: MUTED })]
        })]
      })
    },
    footers: {
      default: new Footer({
        children: [new Paragraph({
          alignment: AlignmentType.CENTER,
          children: [
            new TextRun({ text: "\u7B2C ", size: 18, color: MUTED }),
            new TextRun({ children: [PageNumber.CURRENT], size: 18, color: MUTED }),
            new TextRun({ text: " \u9875", size: 18, color: MUTED })
          ]
        })]
      })
    },
    children: [
      // ===== Title =====
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { after: 200 },
        children: [new TextRun({ text: "\u519C\u836F\u767B\u8BB0\u6570\u636E\u68C0\u7D22\u5206\u6790\u5E73\u53F0", size: 40, bold: true, color: PRIMARY })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { after: 400 },
        children: [new TextRun({ text: "\u4F7F\u7528\u8BF4\u660E", size: 28, color: MUTED })]
      }),

      // ===== Section 1: Start =====
      heading("\u4E00\u3001\u5FEB\u901F\u5F00\u59CB", HeadingLevel.HEADING_1),
      body("\u53CC\u51FB \u201C\u519C\u836F\u767B\u8BB0\u6570\u636E\u68C0\u7D22\u5206\u6790\u5E73\u53F0.exe\u201D \u5373\u53EF\u542F\u52A8\uFF0C\u65E0\u9700\u5B89\u88C5\u4EFB\u4F55\u4F9D\u8D56\u8F6F\u4EF6\u3002"),
      body("\u5E73\u53F0\u5185\u7F6E 55,384 \u6761\u519C\u836F\u767B\u8BB0\u6570\u636E\uFF0C\u8986\u76D6 14 \u4E2A\u5B57\u6BB5\u3002"),

      // ===== Section 2: Modules =====
      heading("\u4E8C\u3001\u529F\u80FD\u6A21\u5757", HeadingLevel.HEADING_1),
      body("\u5E73\u53F0\u5171\u56DB\u4E2A\u529F\u80FD\u9875\u7B7E\uFF0C\u9876\u90E8\u5BFC\u822A\u680F\u5207\u6362\uFF1A"),

      makeTable(
        ["\u9875\u7B7E", "\u529F\u80FD"],
        [
          ["\u6570\u636E\u68C0\u7D22", "\u5173\u952E\u8BCD\u641C\u7D22\u3001\u591A\u6761\u4EF6\u7B5B\u9009\u3001\u67E5\u770B\u8BE6\u60C5\u3001\u5BFC\u51FA CSV"],
          ["\u53EF\u89C6\u5316\u4EEA\u8868\u76D8", "\u7C7B\u522B/\u6BD2\u6027/\u5242\u578B/\u4F01\u4E1A/\u6210\u5206\u5206\u5E03\u56FE\u3001\u767B\u8BB0\u5E74\u4EFD\u8D8B\u52BF"],
          ["\u4EA7\u54C1\u5BF9\u6BD4", "\u8F93\u5165\u4EA7\u54C1\u4FE1\u606F\u81EA\u52A8\u5339\u914D\u76F8\u4F3C\u4EA7\u54C1\uFF1B\u652F\u6301\u4E0A\u4F20 Excel \u6279\u91CF\u5BF9\u6BD4"],
          ["\u6570\u636E\u7BA1\u7406", "\u4E0A\u4F20 Excel \u66F4\u65B0\u6570\u636E\u5E93\uFF0C\u67E5\u770B\u5F53\u524D\u6570\u636E\u6982\u51B5"]
        ],
        [2200, 6806]
      ),

      // ===== 2.1 Search =====
      heading("1. \u6570\u636E\u68C0\u7D22", HeadingLevel.HEADING_2),
      bulletItem("\u5173\u952E\u8BCD\u641C\u7D22\uFF1A\u8F93\u5165\u519C\u836F\u540D\u79F0\u3001\u8BC1\u53F7\u3001\u4F01\u4E1A\u540D\u3001\u6709\u6548\u6210\u5206\u7B49\u4EFB\u610F\u5173\u952E\u8BCD"),
      bulletItem("\u6761\u4EF6\u7B5B\u9009\uFF1A\u4E0B\u62C9\u9009\u62E9\u6216\u8F93\u5165\u519C\u836F\u7C7B\u522B / \u6BD2\u6027 / \u5242\u578B / \u540D\u79F0 / \u4F01\u4E1A / \u6210\u5206"),
      bulletItem("\u65E5\u671F\u8303\u56F4\uFF1A\u6309\u9996\u6B21\u6279\u51C6\u65E5\u671F\u8FC7\u6EE4"),
      bulletItem("\u67E5\u770B\u8BE6\u60C5\uFF1A\u70B9\u51FB\u4EFB\u610F\u4E00\u884C\uFF0C\u5F39\u7A97\u663E\u793A\u8BE5\u8BB0\u5F55\u5168\u90E8 14 \u4E2A\u5B57\u6BB5"),
      bulletItem("\u5BFC\u51FA\uFF1A\u70B9\u51BB\u201C\u5BFC\u51FA CSV\u201D\u4E0B\u8F7D\u5F53\u524D\u7B5B\u9009\u7ED3\u679C\uFF08\u6700\u591A 10,000 \u6761\uFF09"),

      // ===== 2.2 Dashboard =====
      heading("2. \u53EF\u89C6\u5316\u4EEA\u8868\u76D8\uFF08\u4EA4\u4E92\u5F0F\uFF09", HeadingLevel.HEADING_2),
      body("\u4EEA\u8868\u76D8\u652F\u6301\u7B5B\u9009\u3001\u70B9\u51FB\u8054\u52A8\u548C\u4EA4\u4E92\u5F0F\u63A2\u7D22\u3002"),
      new Paragraph({
        spacing: { before: 120, after: 80 },
        children: [new TextRun({ text: "\u7B5B\u9009\u529F\u80FD\uFF1A", bold: true, size: 22, color: TEXT })]
      }),
      bulletItem("\u9876\u90E8\u7B5B\u9009\u680F\uFF1A\u5173\u952E\u8BCD\u641C\u7D22\u3001\u7C7B\u522B/\u6BD2\u6027/\u5242\u578B\u4E0B\u62C9\u3001\u65E5\u671F\u8303\u56F4"),
      bulletItem("\u70B9\u51FB\u56FE\u8868\u5143\u7D20\u7B5B\u9009\uFF1A\u70B9\u51FB\u997C\u56FE\u6247\u533A\u6216\u67F1\u72B6\u56FE\u6761\u76EE\uFF0C\u81EA\u52A8\u7B5B\u9009\u5176\u4ED6\u6240\u6709\u56FE\u8868"),
      bulletItem("\u518D\u6B21\u70B9\u51FB\u540C\u4E00\u5143\u7D20\u53EF\u53D6\u6D88\u7B5B\u9009"),
      bulletItem("\u7B5B\u9009\u6807\u7B7E\uFF1A\u5F53\u524D\u7B5B\u9009\u6761\u4EF6\u4EE5\u6807\u7B7E\u5F62\u5F0F\u5C55\u793A\uFF0C\u70B9\u51FB\u00D7\u53EF\u5355\u72EC\u79FB\u9664"),
      bulletItem("\u201C\u6E05\u9664\u201D\u6309\u94AE\u4E00\u952E\u91CD\u7F6E\u6240\u6709\u7B5B\u9009"),
      new Paragraph({
        spacing: { before: 120, after: 80 },
        children: [new TextRun({ text: "\u56FE\u8868\u5217\u8868\uFF1A", bold: true, size: 22, color: TEXT })]
      }),
      bulletItem("\u519C\u836F\u7C7B\u522B\u5206\u5E03\uFF08\u997C\u56FE\uFF0C\u53EF\u70B9\u51FB\u7B5B\u9009\uFF09"),
      bulletItem("\u6BD2\u6027\u7B49\u7EA7\u5206\u5E03\uFF08\u997C\u56FE\uFF0C\u53EF\u70B9\u51FB\u7B5B\u9009\uFF09"),
      bulletItem("\u5242\u578B TOP 15\uFF08\u67F1\u72B6\u56FE\uFF0C\u53EF\u70B9\u51FB\u7B5B\u9009\uFF09"),
      bulletItem("\u767B\u8BB0\u8BC1\u6301\u6709\u4EBA TOP 20\uFF08\u67F1\u72B6\u56FE\uFF0C\u53EF\u70B9\u51FB\u7B5B\u9009\uFF09"),
      bulletItem("\u6709\u6548\u6210\u5206 TOP 15\uFF08\u67F1\u72B6\u56FE\uFF0C\u53EF\u70B9\u51FB\u7B5B\u9009\uFF09"),
      bulletItem("\u767B\u8BB0\u5E74\u4EFD\u8D8B\u52BF\uFF08\u6298\u7EBF\u56FE\uFF09"),

      // ===== 2.3 Compare =====
      heading("3. \u4EA7\u54C1\u5BF9\u6BD4", HeadingLevel.HEADING_2),
      new Paragraph({
        spacing: { after: 120 },
        children: [new TextRun({ text: "\u5355\u4E2A\u4EA7\u54C1\u5BF9\u6BD4\uFF1A", bold: true, size: 22, color: TEXT })]
      }),
      numberedItem("\u5728\u5DE6\u4FA7\u8868\u5355\u586B\u5165\u4EA7\u54C1\u4FE1\u606F\uFF08\u81F3\u5C11\u586B\u4E00\u9879\uFF09"),
      numberedItem("\u70B9\u51FB\u201C\u5F00\u59CB\u5BF9\u6BD4\u201D"),
      numberedItem("\u7CFB\u7EDF\u6309\u5339\u914D\u5EA6\u6392\u5E8F\u663E\u793A\u76F8\u4F3C\u4EA7\u54C1\uFF0C\u70B9\u51FB\u884C\u53EF\u67E5\u770B\u8BE6\u60C5"),
      new Paragraph({
        spacing: { before: 160, after: 120 },
        children: [new TextRun({ text: "Excel \u6279\u91CF\u5BF9\u6BD4\uFF1A", bold: true, size: 22, color: TEXT })]
      }),
      numberedItem("\u51C6\u5907 Excel \u6587\u4EF6\uFF0C\u8868\u5934\u5305\u542B\uFF1A\u519C\u836F\u540D\u79F0\u3001\u6709\u6548\u6210\u5206\u3001\u5242\u578B\u3001\u767B\u8BB0\u8BC1\u53F7\u3001\u767B\u8BB0\u8BC1\u6301\u6709\u4EBA\u3001\u519C\u836F\u7C7B\u522B\uFF08\u81F3\u5C11\u542B\u4E00\u5217\uFF09"),
      numberedItem("\u70B9\u51FB\u6216\u62D6\u62FD\u4E0A\u4F20 Excel"),
      numberedItem("\u7CFB\u7EDF\u9010\u884C\u5339\u914D\uFF0C\u663E\u793A\u5339\u914D\u6570\u91CF\u3001\u9AD8\u7F6E\u4FE1\u5339\u914D\u6570\u3001\u65E0\u5339\u914D\u6570"),
      numberedItem("\u6BCF\u884C\u5C55\u793A TOP 3 \u76F8\u4F3C\u4EA7\u54C1\u53CA\u5339\u914D\u5206\u6570"),

      // ===== 2.4 Data Management =====
      heading("4. \u6570\u636E\u7BA1\u7406\uFF08\u66F4\u65B0\u6570\u636E\u7528\uFF09", HeadingLevel.HEADING_2),
      new Paragraph({
        spacing: { after: 80 },
        children: [new TextRun({ text: "\u8FD9\u662F\u4F60\u672A\u6765\u66F4\u65B0\u6570\u636E\u7684\u65B9\u5F0F\u3002", italics: true, size: 22, color: MUTED })]
      }),
      new Paragraph({
        spacing: { before: 120, after: 80 },
        children: [new TextRun({ text: "\u64CD\u4F5C\u6B65\u9AA4\uFF1A", bold: true, size: 22, color: TEXT })]
      }),
      new Paragraph({
        numbering: { reference: "numbers2", level: 0 },
        spacing: { after: 80, line: 340 },
        children: [new TextRun({ text: "\u6253\u5F00\u201C\u6570\u636E\u7BA1\u7406\u201D\u9875\u7B7E\uFF0C\u9876\u90E8\u663E\u793A\u5F53\u524D\u6570\u636E\u5E93\u6982\u51B5\uFF08\u603B\u8BB0\u5F55\u6570\u3001\u4F01\u4E1A\u6570\u3001\u8BC1\u53F7\u6570\u3001\u6570\u636E\u5E93\u5927\u5C0F\uFF09", size: 22, color: TEXT })]
      }),
      new Paragraph({
        numbering: { reference: "numbers2", level: 0 },
        spacing: { after: 80, line: 340 },
        children: [new TextRun({ text: "\u9009\u62E9\u5BFC\u5165\u6A21\u5F0F\uFF1A", size: 22, color: TEXT })]
      }),
      bulletItem("\u5408\u5E76\u66F4\u65B0\uFF08\u63A8\u8350\uFF09\uFF1A\u6309\u767B\u8BB0\u8BC1\u53F7\u5339\u914D\uFF0C\u5DF2\u5B58\u5728\u5219\u66F4\u65B0\uFF0C\u4E0D\u5B58\u5728\u5219\u65B0\u589E"),
      bulletItem("\u8FFD\u52A0\u5BFC\u5165\uFF1A\u76F4\u63A5\u6DFB\u52A0\u6240\u6709\u884C\uFF0C\u4E0D\u68C0\u67E5\u91CD\u590D"),
      new Paragraph({
        numbering: { reference: "numbers2", level: 0 },
        spacing: { after: 80, line: 340 },
        children: [new TextRun({ text: "\u70B9\u51FB\u6216\u62D6\u62FD\u4E0A\u4F20 Excel \u6587\u4EF6", size: 22, color: TEXT })]
      }),
      new Paragraph({
        numbering: { reference: "numbers2", level: 0 },
        spacing: { after: 80, line: 340 },
        children: [new TextRun({ text: "\u7CFB\u7EDF\u81EA\u52A8\u89E3\u6790\u8868\u5934\u5E76\u667A\u80FD\u8BC6\u522B\u5B57\u6BB5\uFF08\u652F\u6301\u591A\u79CD\u5199\u6CD5\uFF0C\u5982\u201C\u767B\u8BB0\u8BC1\u53F7\u201D\u4E5F\u80FD\u8BC6\u522B\u201C\u8BC1\u53F7\u201D\u3001\u201C\u767B\u8BB0\u53F7\u201D\u3001\u201CPD\u53F7\u201D\u7B49\uFF09", size: 22, color: TEXT })]
      }),
      new Paragraph({
        numbering: { reference: "numbers2", level: 0 },
        spacing: { after: 80, line: 340 },
        children: [new TextRun({ text: "\u9884\u89C8\u7ED3\u679C\uFF1A\u67E5\u770B\u8BC6\u522B\u5230\u7684\u5B57\u6BB5\u3001\u672A\u8BC6\u522B\u7684\u5217\u3001\u524D 5 \u884C\u6570\u636E\u6837\u4F8B", size: 22, color: TEXT })]
      }),
      new Paragraph({
        numbering: { reference: "numbers2", level: 0 },
        spacing: { after: 80, line: 340 },
        children: [new TextRun({ text: "\u786E\u8BA4\u65E0\u8BEF\u540E\u70B9\u51FB\u201C\u786E\u8BA4\u5BFC\u5165\u201D", size: 22, color: TEXT })]
      }),
      new Paragraph({
        numbering: { reference: "numbers2", level: 0 },
        spacing: { after: 80, line: 340 },
        children: [new TextRun({ text: "\u5BFC\u5165\u5B8C\u6210\uFF0C\u663E\u793A\u65B0\u589E / \u66F4\u65B0 / \u9519\u8BEF\u7EDF\u8BA1", size: 22, color: TEXT })]
      }),

      new Paragraph({
        spacing: { before: 200, after: 80 },
        children: [new TextRun({ text: "Excel \u8981\u6C42\uFF1A", bold: true, size: 22, color: TEXT })]
      }),
      bulletItem("\u683C\u5F0F\uFF1A.xlsx"),
      bulletItem("\u7B2C\u4E00\u884C\u4E3A\u8868\u5934"),
      bulletItem("\u8868\u5934\u540D\u79F0\u5C3D\u91CF\u5305\u542B\uFF1A\u767B\u8BB0\u8BC1\u53F7\u3001\u519C\u836F\u540D\u79F0\u3001\u6709\u6548\u6210\u5206\u3001\u5242\u578B\u3001\u767B\u8BB0\u8BC1\u6301\u6709\u4EBA\u3001\u519C\u836F\u7C7B\u522B \u7B49\u5173\u952E\u8BCD"),

      // ===== Section 3: Fields =====
      new Paragraph({ children: [new PageBreak()] }),
      heading("\u4E09\u3001\u6570\u636E\u5B57\u6BB5\u8BF4\u660E", HeadingLevel.HEADING_1),
      makeTable(
        ["\u5B57\u6BB5", "\u8BF4\u660E"],
        [
          ["\u767B\u8BB0\u8BC1\u53F7", "\u519C\u836F\u767B\u8BB0\u8BC1\u7F16\u53F7\uFF0C\u5982 PD20091234"],
          ["\u9996\u6B21\u6279\u51C6\u65E5\u671F", "\u767B\u8BB0\u8BC1\u9996\u6B21\u6279\u51C6\u65F6\u95F4"],
          ["\u6709\u6548\u671F\u81F3", "\u767B\u8BB0\u8BC1\u6709\u6548\u671F\u622A\u6B62\u65F6\u95F4"],
          ["\u519C\u836F\u540D\u79F0", "\u4EA7\u54C1\u540D\u79F0"],
          ["\u6BD2\u6027", "\u6BD2\u6027\u7B49\u7EA7\uFF0C\u5982\u4F4E\u6BD2\u3001\u4E2D\u7B49\u6BD2"],
          ["\u5242\u578B", "\u5982\u4E73\u6CB9\u3001\u60AC\u6D6E\u5242\u3001\u53EF\u6E7F\u6027\u7C89\u5242"],
          ["\u767B\u8BB0\u8BC1\u6301\u6709\u4EBA", "\u767B\u8BB0\u4F01\u4E1A\u540D\u79F0"],
          ["\u519C\u836F\u7C7B\u522B", "\u5982\u6740\u866B\u5242\u3001\u6740\u83CC\u5242\u3001\u9664\u8349\u5242"],
          ["\u603B\u6709\u6548\u6210\u5206\u542B\u91CF", "\u5982 20%"],
          ["\u6709\u6548\u6210\u5206", "\u6709\u6548\u6210\u5206\u4E2D\u6587\u540D"],
          ["\u6709\u6548\u6210\u5206\u82F1\u6587\u540D", "\u6709\u6548\u6210\u5206\u82F1\u6587"],
          ["\u6709\u6548\u6210\u5206\u542B\u91CF", "\u5982 10%"],
          ["\u5236\u5242\u7528\u836F\u91CF", "\u7528\u836F\u91CF\u4FE1\u606F"],
          ["\u5907\u6CE8", "\u8865\u5145\u8BF4\u660E"]
        ],
        [3000, 6006]
      ),

      // ===== Section 4: FAQ =====
      heading("\u56DB\u3001\u5E38\u89C1\u95EE\u9898", HeadingLevel.HEADING_1),

      new Paragraph({
        spacing: { before: 120, after: 60 },
        children: [new TextRun({ text: "Q\uFF1A\u6253\u5F00\u5E94\u7528\u540E\u767D\u5C4F\uFF1F", bold: true, size: 22, color: TEXT })]
      }),
      body("A\uFF1A\u8BF7\u786E\u4FDD\u7535\u8111\u5DF2\u8FDE\u63A5\u7F51\u7EDC\uFF0C\u754C\u9762\u4F7F\u7528\u4E86\u5728\u7EBF\u56FE\u8868\u5E93 CDN \u8D44\u6E90\u3002"),

      new Paragraph({
        spacing: { before: 160, after: 60 },
        children: [new TextRun({ text: "Q\uFF1A\u5BFC\u5165 Excel \u540E\u6570\u636E\u6CA1\u6709\u66F4\u65B0\uFF1F", bold: true, size: 22, color: TEXT })]
      }),
      body("A\uFF1A\u68C0\u67E5 Excel \u8868\u5934\u662F\u5426\u5305\u542B\u53EF\u8BC6\u522B\u7684\u5173\u952E\u8BCD\u3002\u9884\u89C8\u6B65\u9AA4\u4F1A\u663E\u793A\u8BC6\u522B\u5230\u7684\u5B57\u6BB5\uFF0C\u5982\u672A\u8BC6\u522B\u8BF7\u4FEE\u6539\u8868\u5934\u540E\u91CD\u8BD5\u3002"),

      new Paragraph({
        spacing: { before: 160, after: 60 },
        children: [new TextRun({ text: "Q\uFF1A\u6570\u636E\u5E93\u6587\u4EF6\u5728\u54EA\u91CC\uFF1F", bold: true, size: 22, color: TEXT })]
      }),
      body("A\uFF1A\u5728 exe \u6587\u4EF6\u540C\u76EE\u5F55\u4E0B\u7684 pesticide.db\uFF0C\u9996\u6B21\u8FD0\u884C\u65F6\u81EA\u52A8\u751F\u6210\u3002\u5982\u9700\u91CD\u7F6E\uFF0C\u5220\u9664\u8BE5\u6587\u4EF6\u540E\u91CD\u542F\u5E94\u7528\u5373\u53EF\u6062\u590D\u521D\u59CB\u6570\u636E\u3002"),

      new Paragraph({
        spacing: { before: 160, after: 60 },
        children: [new TextRun({ text: "Q\uFF1A\u5BFC\u51FA\u7684 CSV \u7528 Excel \u6253\u5F00\u4E2D\u6587\u4E71\u7801\uFF1F", bold: true, size: 22, color: TEXT })]
      }),
      body("A\uFF1A\u7528\u8BB0\u4E8B\u672C\u6253\u5F00 CSV \u2192 \u53E6\u5B58\u4E3A \u2192 \u9009\u62E9 UTF-8 \u7F16\u7801 \u2192 \u7528 Excel \u91CD\u65B0\u6253\u5F00\u3002"),

      new Paragraph({
        spacing: { before: 160, after: 60 },
        children: [new TextRun({ text: "Q\uFF1A\u53D1\u7ED9\u522B\u4EBA\u6253\u4E0D\u5F00\uFF1F", bold: true, size: 22, color: TEXT })]
      }),
      body("A\uFF1A\u5FC5\u987B\u53D1\u9001\u6574\u4E2A\u6587\u4EF6\u5939\uFF08\u542B exe \u548C _internal \u76EE\u5F55\uFF09\uFF0C\u4E0D\u80FD\u53EA\u53D1 exe\u3002\u5BF9\u65B9\u89E3\u538B\u540E\u53CC\u51FB exe \u5373\u53EF\u8FD0\u884C\u3002\u5982\u5BF9\u65B9\u7535\u8111\u6CA1\u6709 WebView2\uFF0C\u7CFB\u7EDF\u4F1A\u81EA\u52A8\u7528\u6D4F\u89C8\u5668\u6253\u5F00\u3002"),

      new Paragraph({
        spacing: { before: 160, after: 60 },
        children: [new TextRun({ text: "Q\uFF1A\u80FD\u5426\u90E8\u7F72\u5230\u4E91\u7AEF\u8BA9\u5927\u5BB6\u901A\u8FC7\u7F51\u5740\u8BBF\u95EE\uFF1F", bold: true, size: 22, color: TEXT })]
      }),
      body("A\uFF1A\u53EF\u4EE5\u3002\u5C06\u4EE3\u7801\u4E0A\u4F20 GitHub\uFF0C\u518D\u90E8\u7F72\u5230 Render.com \u514D\u8D39\u4E91\u7AEF\uFF0C\u83B7\u5F97\u516C\u7F51\u5740\u3002\u53C2\u89C1\u540C\u76EE\u5F55\u4E0B\u7684\u300A\u90E8\u7F72\u6307\u5357.md\u300B\u3002"),
    ]
  }]
});

const outputPath = "C:\\Users\\2023-06-24-006\\WorkBuddy\\2026-07-14-09-35-00\\\u519C\u836F\u767B\u8BB0\u6570\u636E\u68C0\u7D22\u5206\u6790\u5E73\u53F0\\\u4F7F\u7528\u8BF4\u660E.docx";

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync(outputPath, buffer);
  console.log("Done: " + outputPath);
});
