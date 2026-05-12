const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  ImageRun, Header, Footer, AlignmentType, HeadingLevel, BorderStyle,
  WidthType, ShadingType, VerticalAlign, PageNumber, PageBreak,
  LevelFormat, TableOfContents
} = require('docx');
const fs = require('fs');

// ── Colour palette ──────────────────────────────────────────────────────────
const C = {
  navy:    '1E3A5F',
  blue:    '2563EB',
  teal:    '0F766E',
  slate:   '475569',
  light:   'EFF6FF',
  headerBg:'1E3A5F',
  rowAlt:  'F1F5F9',
  white:   'FFFFFF',
  code:    'F8FAFC',
  codeBdr: 'CBD5E1',
  accent:  '3B82F6',
};

// ── Helper – single border object ─────────────────────────────────────────
const bdr = (color = C.codeBdr, sz = 4) =>
  ({ style: BorderStyle.SINGLE, size: sz, color });
const noBdr = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const allBorders = (color, sz = 4) =>
  ({ top: bdr(color, sz), bottom: bdr(color, sz), left: bdr(color, sz), right: bdr(color, sz) });

// ── Helper – heading ───────────────────────────────────────────────────────
const h1 = (text) => new Paragraph({
  heading: HeadingLevel.HEADING_1,
  spacing: { before: 320, after: 120 },
  border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: C.blue, space: 4 } },
  children: [new TextRun({ text, font: 'Arial', size: 32, bold: true, color: C.navy })]
});

const h2 = (text) => new Paragraph({
  heading: HeadingLevel.HEADING_2,
  spacing: { before: 240, after: 80 },
  children: [new TextRun({ text, font: 'Arial', size: 26, bold: true, color: C.blue })]
});

const h3 = (text) => new Paragraph({
  heading: HeadingLevel.HEADING_3,
  spacing: { before: 160, after: 60 },
  children: [new TextRun({ text, font: 'Arial', size: 22, bold: true, color: C.teal })]
});

// ── Helper – body paragraph ────────────────────────────────────────────────
const p = (text, opts = {}) => new Paragraph({
  spacing: { before: 60, after: 100 },
  children: [new TextRun({ text, font: 'Arial', size: 22, color: '1E293B', ...opts })]
});

const pEmpty = () => new Paragraph({ spacing: { before: 40, after: 40 }, children: [] });

// ── Helper – bullet ────────────────────────────────────────────────────────
const bullet = (text, bold = false, level = 0) => new Paragraph({
  numbering: { reference: 'bullets', level },
  spacing: { before: 40, after: 40 },
  children: [new TextRun({ text, font: 'Arial', size: 22, bold, color: '1E293B' })]
});

const numberedItem = (text) => new Paragraph({
  numbering: { reference: 'numbers', level: 0 },
  spacing: { before: 60, after: 60 },
  children: [new TextRun({ text, font: 'Arial', size: 22, color: '1E293B' })]
});

// ── Helper – inline code / code block ─────────────────────────────────────
const codeBlock = (lines) => {
  const cellContent = lines.map(line => new Paragraph({
    spacing: { before: 20, after: 20 },
    children: [new TextRun({ text: line, font: 'Courier New', size: 18, color: '1E293B' })]
  }));
  return new Table({
    width: { size: 9360, type: WidthType.DXA },
    columnWidths: [9360],
    rows: [new TableRow({
      children: [new TableCell({
        borders: allBorders(C.codeBdr, 4),
        shading: { fill: C.code, type: ShadingType.CLEAR },
        margins: { top: 120, bottom: 120, left: 200, right: 200 },
        width: { size: 9360, type: WidthType.DXA },
        children: cellContent
      })]
    })]
  });
};

// ── Helper – general table ─────────────────────────────────────────────────
const makeTable = (headers, rows, colWidths) => {
  const totalW = colWidths.reduce((a, b) => a + b, 0);
  const hdrRow = new TableRow({
    tableHeader: true,
    children: headers.map((h, i) => new TableCell({
      borders: allBorders(C.navy, 6),
      shading: { fill: C.headerBg, type: ShadingType.CLEAR },
      margins: { top: 100, bottom: 100, left: 120, right: 120 },
      width: { size: colWidths[i], type: WidthType.DXA },
      verticalAlign: VerticalAlign.CENTER,
      children: [new Paragraph({
        children: [new TextRun({ text: h, font: 'Arial', size: 20, bold: true, color: C.white })]
      })]
    }))
  });
  const bodyRows = rows.map((row, ri) => new TableRow({
    children: row.map((cell, ci) => new TableCell({
      borders: allBorders(C.codeBdr, 4),
      shading: { fill: ri % 2 === 0 ? C.white : C.rowAlt, type: ShadingType.CLEAR },
      margins: { top: 80, bottom: 80, left: 120, right: 120 },
      width: { size: colWidths[ci], type: WidthType.DXA },
      verticalAlign: VerticalAlign.CENTER,
      children: [new Paragraph({
        children: [new TextRun({ text: cell, font: 'Arial', size: 20, color: '1E293B' })]
      })]
    }))
  }));
  return new Table({ width: { size: totalW, type: WidthType.DXA }, columnWidths: colWidths, rows: [hdrRow, ...bodyRows] });
};

// ── Helper – image paragraph ───────────────────────────────────────────────
const imgPara = (filePath, w, h, caption) => {
  const data = fs.readFileSync(filePath);
  const items = [
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { before: 120, after: 60 },
      children: [new ImageRun({
        type: 'png', data,
        transformation: { width: w, height: h },
        altText: { title: caption, description: caption, name: caption }
      })]
    })
  ];
  if (caption) items.push(new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 0, after: 160 },
    children: [new TextRun({ text: `Figure: ${caption}`, font: 'Arial', size: 18, italics: true, color: C.slate })]
  }));
  return items;
};

// ── Helper – info box (shaded callout) ────────────────────────────────────
const infoBox = (label, text, fillColor = C.light) => new Table({
  width: { size: 9360, type: WidthType.DXA },
  columnWidths: [9360],
  rows: [new TableRow({
    children: [new TableCell({
      borders: { top: bdr(C.accent, 12), bottom: bdr(C.codeBdr), left: bdr(C.codeBdr), right: bdr(C.codeBdr) },
      shading: { fill: fillColor, type: ShadingType.CLEAR },
      margins: { top: 100, bottom: 100, left: 200, right: 200 },
      width: { size: 9360, type: WidthType.DXA },
      children: [
        new Paragraph({ children: [new TextRun({ text: label, font: 'Arial', size: 20, bold: true, color: C.blue })] }),
        new Paragraph({ spacing: { before: 40 }, children: [new TextRun({ text, font: 'Arial', size: 20, color: '334155' })] })
      ]
    })]
  })]
});

// ═══════════════════════════════════════════════════════════════════════════
// DOCUMENT BUILD
// ═══════════════════════════════════════════════════════════════════════════
const doc = new Document({
  numbering: {
    config: [
      { reference: 'bullets',
        levels: [{ level: 0, format: LevelFormat.BULLET, text: '\u2022', alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } },
          { level: 1, format: LevelFormat.BULLET, text: '\u25E6', alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 1080, hanging: 360 } } } }] },
      { reference: 'numbers',
        levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] }
    ]
  },
  styles: {
    default: { document: { run: { font: 'Arial', size: 22, color: '1E293B' } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 32, bold: true, font: 'Arial', color: C.navy },
        paragraph: { spacing: { before: 320, after: 120 }, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 26, bold: true, font: 'Arial', color: C.blue },
        paragraph: { spacing: { before: 240, after: 80 }, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 22, bold: true, font: 'Arial', color: C.teal },
        paragraph: { spacing: { before: 160, after: 60 }, outlineLevel: 2 } },
    ]
  },
  sections: [
    // ── COVER PAGE ──────────────────────────────────────────────────────
    {
      properties: {
        page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } }
      },
      children: [
        // Top accent bar (simulated with a shaded table)
        new Table({
          width: { size: 9360, type: WidthType.DXA },
          columnWidths: [9360],
          rows: [new TableRow({ children: [new TableCell({
            borders: allBorders(C.navy, 1),
            shading: { fill: C.headerBg, type: ShadingType.CLEAR },
            margins: { top: 300, bottom: 300, left: 400, right: 400 },
            width: { size: 9360, type: WidthType.DXA },
            children: [
              new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: 'CL2006 \u2022 Operating Systems Lab', font: 'Arial', size: 22, color: 'A5C8F0' })] }),
            ]
          })] })]
        }),
        pEmpty(), pEmpty(), pEmpty(),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 200, after: 80 }, children: [
          new TextRun({ text: 'Hospital Patient Triage &', font: 'Arial', size: 52, bold: true, color: C.navy })
        ]}),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 200 }, children: [
          new TextRun({ text: 'Bed Allocator', font: 'Arial', size: 52, bold: true, color: C.blue })
        ]}),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 80 }, children: [
          new TextRun({ text: 'Project Report', font: 'Arial', size: 32, color: C.slate })
        ]}),
        pEmpty(),
        // Divider
        new Paragraph({ alignment: AlignmentType.CENTER, border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: C.accent, space: 1 } }, children: [] }),
        pEmpty(), pEmpty(),
        // Meta info table
        new Table({
          width: { size: 6000, type: WidthType.DXA },
          columnWidths: [2000, 4000],
          rows: [
            ['Date', 'May 8, 2026'],
            ['Course', 'CL2006 \u2014 Operating Systems Lab'],
          ].map(([label, value], ri) => new TableRow({ children: [
            new TableCell({ borders: allBorders(C.codeBdr), shading: { fill: ri % 2 === 0 ? 'EFF6FF' : C.white, type: ShadingType.CLEAR }, margins: { top: 80, bottom: 80, left: 120, right: 120 }, width: { size: 2000, type: WidthType.DXA },
              children: [new Paragraph({ children: [new TextRun({ text: label, font: 'Arial', size: 20, bold: true, color: C.slate })] })] }),
            new TableCell({ borders: allBorders(C.codeBdr), shading: { fill: ri % 2 === 0 ? 'EFF6FF' : C.white, type: ShadingType.CLEAR }, margins: { top: 80, bottom: 80, left: 120, right: 120 }, width: { size: 4000, type: WidthType.DXA },
              children: [new Paragraph({ children: [new TextRun({ text: value, font: 'Arial', size: 20, color: '1E293B' })] })] })
          ]}))
        }),
        pEmpty(), pEmpty(),
        new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: 'Group Members', font: 'Arial', size: 24, bold: true, color: C.navy })] }),
        pEmpty(),
        makeTable(
          ['Name', 'Student ID'],
          [
            ['Muhammad Abdullah Khan', '24F-0626'],
            ['Muhammad Zunair Haider', '24F-590'],
            ['Waleed bin Nasir',       '24F-0516'],
          ],
          [5500, 3860]
        ),
        new Paragraph({ children: [new PageBreak()] }),
      ]
    },

    // ── MAIN CONTENT ────────────────────────────────────────────────────
    {
      properties: {
        page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, right: 1440, bottom: 1300, left: 1440 } }
      },
      headers: {
        default: new Header({ children: [new Paragraph({
          border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: C.blue, space: 4 } },
          children: [
            new TextRun({ text: 'Hospital Patient Triage & Bed Allocator', font: 'Arial', size: 18, bold: true, color: C.navy }),
            new TextRun({ text: '\t\tCL2006 \u2014 Operating Systems Lab', font: 'Arial', size: 18, color: C.slate }),
          ],
          tabStops: [{ type: 'right', position: 9360 }]
        })] })
      },
      footers: {
        default: new Footer({ children: [new Paragraph({
          border: { top: { style: BorderStyle.SINGLE, size: 4, color: C.codeBdr, space: 4 } },
          alignment: AlignmentType.CENTER,
          children: [
            new TextRun({ text: 'Page ', font: 'Arial', size: 18, color: C.slate }),
            new TextRun({ children: [PageNumber.CURRENT], font: 'Arial', size: 18, color: C.slate }),
            new TextRun({ text: ' of ', font: 'Arial', size: 18, color: C.slate }),
            new TextRun({ children: [PageNumber.TOTAL_PAGES], font: 'Arial', size: 18, color: C.slate }),
          ]
        })] })
      },
      children: [
        // ── TOC ──────────────────────────────────────────────────────────
        h1('Table of Contents'),
        new TableOfContents('Table of Contents', { hyperlink: true, headingStyleRange: '1-3' }),
        new Paragraph({ children: [new PageBreak()] }),

        // ── 1. INTRODUCTION ───────────────────────────────────────────────
        h1('1. Introduction'),

        h2('1.1 Problem Statement'),
        p('Managing a hospital emergency room requires handling concurrent patient arrivals, assigning treatment priorities based on severity, and effectively allocating limited physical resources (hospital beds) without deadlocks or race conditions.'),

        h2('1.2 Objectives'),
        p('This project simulates a hospital admissions system to demonstrate core Operating System concepts:'),
        bullet('Process Management: Spawning independent treatment processes for each patient.', true),
        bullet('Inter-Process Communication (IPC): Transferring patient data between the terminal, admissions daemon, and simulator processes using named pipes (FIFOs) and POSIX shared memory.'),
        bullet('CPU Scheduling: Simulating FCFS, SJF, and Priority scheduling algorithms on patient admission records.', true),
        bullet('Thread Synchronization: Using pthreads, mutexes, condition variables, and semaphores to coordinate concurrent hospital staff actions.'),
        bullet('Memory Management: Treating hospital beds as memory partitions and implementing Best-Fit, First-Fit, and Worst-Fit allocation strategies, alongside simulated paging.', true),

        h2('1.3 System Overview'),
        p('Patients arrive via the Triage Terminal (Bash script) and are piped to the Admissions Manager daemon. A Receptionist thread queues them, while a Scheduler thread allocates beds (ICU, Isolation, or General) using counting semaphores. Upon admission, a patient_simulator process is forked to simulate treatment duration. Upon completion, Nurse threads process discharges and coalesce freed memory blocks.'),

        new Paragraph({ children: [new PageBreak()] }),

        // ── 2. SYSTEM DESIGN ──────────────────────────────────────────────
        h1('2. System Design'),

        h2('2.1 Architecture Diagram'),
        p('The diagram below illustrates the full pipeline from patient entry to discharge, including all IPC channels and thread interactions.'),
        pEmpty(),
        ...imgPara('/home/claude/diagrams/arch.png', 600, 400, 'Hospital Triage System \u2014 Architecture Diagram'),

        h2('2.2 Component Descriptions'),
        makeTable(
          ['Component', 'File', 'Role'],
          [
            ['Admissions Manager', 'admissions_manager.c', 'Central daemon running multiple threads for queuing, scheduling, and bed allocation.'],
            ['Patient Simulator',  'patient_simulator.c',  'Lightweight binary execv\'d per patient; simulates treatment duration then signals discharge.'],
            ['Triage Script',      'triage.sh',            'Validates user input, calculates triage priority (1\u20135), and pipes data to the daemon via FIFO.'],
            ['Bed Map',            'bed.h',                'Shared memory structure containing partition metadata, counting semaphores, and a page table.'],
          ],
          [2200, 2400, 4760]
        ),

        pEmpty(),
        h2('2.3 Data Flow'),
        numberedItem('User enters data in triage.sh.'),
        numberedItem('Data formatted as pid|name|age|severity|priority|units|symptoms is written to TRIAGE_FIFO.'),
        numberedItem('Receptionist reads FIFO, parses to PatientRecord, and pushes to a Min-Heap Priority Queue.'),
        numberedItem('Scheduler pops the queue, waits on the Ward Semaphore, locks the BedMap mutex, and assigns a partition using the active allocation strategy (Best/First/Worst-Fit).'),
        numberedItem('Scheduler forks patient_simulator, passing the bed assignment as arguments.'),
        numberedItem('Simulator finishes treatment, writes pid|bed|DISCHARGE to SIM_FIFO.'),
        numberedItem('Nurse thread reads SIM_FIFO, frees the partition, coalesces memory, and releases the semaphore.'),

        new Paragraph({ children: [new PageBreak()] }),

        // ── 3. PHASE 1 – SHELL SCRIPTING ──────────────────────────────────
        h1('3. Phase 1 \u2014 Shell Scripting'),
        p('The project uses robust Bash scripting to manage system lifecycles and interact with the compiled C binaries.'),

        h2('3.1 start_hospital.sh'),
        p('Bootstraps the environment by creating FIFOs, compiling the C source via make, and launching the admissions daemon in the background. Accepts an allocator strategy argument (BEST_FIT | FIRST_FIT | WORST_FIT).'),
        pEmpty(),
        codeBlock([
          '$ ./scripts/start_hospital.sh BEST_FIT',
          'Hospital Triage System - Startup',
          '--------------------------------',
          '[1/4] Compiling with allocator strategy: BEST_FIT ...',
          'Compile OK.',
          '[2/4] Creating FIFOs ...',
          'FIFOs ready.',
          '[3/4] Starting Admissions Manager ...',
          'Admissions Manager running (PID=28194).',
          '[4/4] System ready!',
        ]),

        h2('3.2 triage.sh'),
        p('Collects patient data interactively or via CLI arguments and calculates priority according to the rules below:'),
        makeTable(
          ['Severity Range', 'Priority', 'Units Requested'],
          [
            ['9 \u2013 10', '1 (Critical)', '3'],
            ['7 \u2013 8',  '2 (Urgent)',   '3'],
            ['5 \u2013 6',  '3 (Moderate)', '2'],
            ['1 \u2013 4',  '4 / 5 (Low)',  '1'],
          ],
          [2600, 3160, 3600]
        ),
        pEmpty(),
        codeBlock([
          '$ ./scripts/triage.sh "John Doe" 45 8 "Chest Pain"',
          '[TRIAGE] Registered \'John Doe\' (severity=8, priority=2, units=3).',
        ]),

        h2('3.3 stress_test.sh'),
        p('Automates the submission of N concurrent patients (default 20) with randomised attributes to test system stability and thread synchronisation under load.'),

        h2('3.4 stop_hospital.sh'),
        p('Ensures graceful degradation. Sends SIGTERM to the daemon, kills stray simulators, removes FIFOs and shared memory segments, and prints a final statistical summary of the run.'),

        new Paragraph({ children: [new PageBreak()] }),

        // ── 4. PHASE 2 ────────────────────────────────────────────────────
        h1('4. Phase 2 \u2014 Process Management & IPC'),

        h2('4.1 Process Lifecycle'),
        p('The Scheduler thread in admissions_manager.c acts as the parent process. Once a bed is allocated, it forks the patient simulator:'),
        pEmpty(),
        codeBlock([
          'pid_t pid = fork();',
          'if (pid == 0) {',
          '    char *args[] = {',
          '        "./patient_simulator", id_str, name, sev_str, prio_str, bed_str, NULL',
          '    };',
          '    execv("./patient_simulator", args);',
          '    _exit(EXIT_FAILURE);',
          '}',
        ]),
        pEmpty(),
        infoBox('Zombie Prevention', 'A SIGCHLD handler reaps zombie processes asynchronously: while (waitpid(-1, NULL, WNOHANG) > 0) {} — this is critical during stress tests where many simulators may complete simultaneously.'),

        h2('4.2 IPC Design'),
        makeTable(
          ['Channel', 'Type', 'Direction', 'Purpose'],
          [
            ['TRIAGE_FIFO', 'Named FIFO', 'triage.sh \u2192 daemon', 'Patient ingestion from terminal to admissions manager.'],
            ['SIM_FIFO',    'Named FIFO', 'simulator \u2192 nurse',  'Discharge signals from patient processes to nurse threads.'],
            ['BedMap',      'POSIX shm',  'Shared (threads)',        'Shared bed-allocation data structure with semaphores and page table.'],
          ],
          [1800, 1800, 2400, 3360]
        ),

        pEmpty(),
        h2('4.3 CPU Scheduling Simulation'),
        p('The daemon collects arrival, admission, and discharge timestamps and simulates all three standard OS scheduling algorithms, writing results to schedule_log.txt.'),
        pEmpty(),
        codeBlock([
          '=== GANTT CHART & SCHEDULING METRICS ===',
          'Strategy: BEST_FIT',
          '',
          '--- Priority Scheduling Simulation ---',
          'PID      Name       Priority  Burst  Arrival   Admitted  Discharged',
          '38693    Alice_1    1         3      13:49:55  13:49:55  13:50:09',
          '32361    Bob_2      1         3      13:50:00  13:50:00  13:50:08',
          '88432    Carlos_3   3         2      13:50:01  13:50:01  13:50:06',
          '',
          'Metrics:',
          'Average Waiting Time:    0.00 seconds',
          'Average Turnaround Time: 9.00 seconds',
        ]),

        new Paragraph({ children: [new PageBreak()] }),

        // ── 5. PHASE 3 ────────────────────────────────────────────────────
        h1('5. Phase 3 \u2014 Thread Synchronisation'),

        h2('5.1 Thread Architecture'),
        makeTable(
          ['Thread', 'Count', 'Role', 'Pattern'],
          [
            ['Receptionist', '1', 'Reads TRIAGE_FIFO; pushes to Min-Heap priority queue.', 'Producer'],
            ['Scheduler',    '1', 'Pops queue; acquires semaphores; allocates beds; forks simulator.', 'Consumer'],
            ['Nurse \u2014 ICU',       '1', 'Monitors SIM_FIFO for ICU discharges; frees partitions.', 'Consumer'],
            ['Nurse \u2014 Isolation', '1', 'Monitors SIM_FIFO for Isolation discharges.', 'Consumer'],
            ['Nurse \u2014 General',   '1', 'Monitors SIM_FIFO for General ward discharges.', 'Consumer'],
          ],
          [2000, 900, 4000, 1460 + 1000]
        ),

        pEmpty(),
        h2('5.2 Mutex & Condition Variable Usage'),
        p('The priority queue is protected by pthread_mutex_t g_queue.lock. To prevent the Scheduler from busy-waiting when physical beds are full despite available semaphore tokens (a situation caused by partition fragmentation), a condition variable is employed:'),
        pEmpty(),
        codeBlock([
          'pthread_mutex_lock(&g_bedmap->lock);',
          'int bed = allocate_bed(g_bedmap, &rec);',
          'while (bed < 0 && g_running) {',
          '    pthread_cond_wait(&g_bedmap->bed_free, &g_bedmap->lock);',
          '    bed = allocate_bed(g_bedmap, &rec);',
          '}',
          'pthread_mutex_unlock(&g_bedmap->lock);',
        ]),

        h2('5.3 Semaphore Scenario'),
        p('Counting semaphores prevent over-admitting to wards. ICU has 4 partitions initialised with sem_init(&icu_sem, 1, 4). The following log excerpt illustrates a block-and-release cycle:'),
        pEmpty(),
        codeBlock([
          '[13:49:55] [SEMAPHORE] ICU full \u2014 patient 9912 (Diana) waiting for slot...',
          '... (Diana is blocked) ...',
          '[13:50:09] [PID=28514] Patient \'Alice_1\' treatment complete (14s). Bed 0 now free.',
          '[13:50:09] [NURSE-ICU] Processing discharge for patient 38693',
          '[13:50:09] [SEMAPHORE] ICU slot freed \u2014 patient 38693 discharged',
          '[13:50:09] [SEMAPHORE] ICU slot acquired \u2014 admitting patient 9912 (Diana)',
        ]),

        new Paragraph({ children: [new PageBreak()] }),

        // ── 6. PHASE 4 ────────────────────────────────────────────────────
        h1('6. Phase 4 \u2014 Memory Management'),

        h2('6.1 Memory Layout'),
        p('Hospital beds are modelled as a contiguous array of Care Units partitioned into three wards. Each ward is managed as a separate memory region with independent allocation and coalescing logic.'),
        pEmpty(),
        ...imgPara('/home/claude/diagrams/memory.png', 620, 240, 'Hospital Bed Memory Layout \u2014 Ward Partition Map'),

        makeTable(
          ['Ward', 'Partitions', 'Units / Partition', 'Total Units'],
          [
            ['ICU',       '4',  '3', '12'],
            ['Isolation', '4',  '2', '8'],
            ['General',   '12', '1', '12'],
          ],
          [2200, 2200, 2700, 2260]
        ),

        pEmpty(),
        h2('6.2 Allocation Strategy Comparison'),
        p('Best-Fit Trace example \u2014 patient requires 2 units in Isolation. Available free partitions: P1 (4 units), P2 (2 units), P3 (6 units).'),
        makeTable(
          ['Strategy', 'Chosen Partition', 'Reasoning', 'Fragmentation'],
          [
            ['First-Fit', 'P1 (4 units)', 'First partition with sufficient space.',               'Leaves 2-unit wasted fragment in P1.'],
            ['Best-Fit',  'P2 (2 units)', 'Smallest partition that satisfies the request exactly.', 'Zero internal fragment (exact match).'],
            ['Worst-Fit', 'P3 (6 units)', 'Largest partition; leaves biggest remainder.',          'Leaves 4-unit fragment in P3.'],
          ],
          [1600, 2200, 3200, 2360]
        ),
        pEmpty(),
        codeBlock([
          '[ALLOC_COMPARE] Ward=Isolation  FirstFitIdx=0  BestFitIdx=1  WorstFitIdx=2  ChosenIdx=1  Strategy=BEST_FIT',
        ]),

        h2('6.3 Fragmentation Statistics'),
        p('Extracted from memory_log.txt after a sample run. Coalescing on free (left and right neighbour merging) keeps external fragmentation near 0%.'),
        pEmpty(),
        makeTable(
          ['Timestamp', 'Ward', 'Free Units', 'Largest Free Block', 'External Fragmentation'],
          [
            ['13:49:55', 'ICU',       '9', '9', '0.00%'],
            ['13:50:00', 'ICU',       '6', '6', '0.00%'],
            ['13:50:01', 'Isolation', '6', '6', '0.00%'],
          ],
          [1800, 1600, 1700, 2460, 1800]
        ),

        pEmpty(),
        h2('6.4 Paging Simulation'),
        p('A simulated page table maps care units into fixed-size pages (PAGE_SIZE = 2). When a patient requires an odd number of units, internal fragmentation occurs:'),
        pEmpty(),
        codeBlock([
          '[PAGING] Patient 38693: 3 units \u2192 2 pages (page_size=2). Internal Fragmentation: 1 wasted unit(s)',
          '[PAGE TABLE] 38693  38693  -1  -1  -1  -1  -1  -1  ...',
        ]),
        pEmpty(),
        infoBox('Internal vs External Fragmentation', 'Internal fragmentation arises from paging (unused space within an allocated page). External fragmentation arises from allocation strategies leaving unusable gaps between partitions. Coalescing eliminates external fragmentation; over-allocation by page-rounding is the only source of internal fragmentation in this system.'),

        new Paragraph({ children: [new PageBreak()] }),

        // ── 7. TESTING ────────────────────────────────────────────────────
        h1('7. Testing'),
        makeTable(
          ['Test Case', 'Expected Outcome', 'Actual Outcome'],
          [
            ['Interactive Triage',       'Patient parsed, sent to FIFO, admitted by Scheduler.',                                      '[TRIAGE] Registered \'Ali\'\n[SCHEDULER] ICU slot acquired'],
            ['Concurrency (Stress Test)','20 patients arrive simultaneously. Semaphores block excess; threads process sequentially.',  '[SEMAPHORE] General full...\n[SEMAPHORE] slot freed\n(No crashes or segfaults)'],
            ['Allocator Swapping',       'Sending SIGUSR1 to daemon changes active allocation algorithm.',                            '[STRATEGY] Switched to FIRST_FIT via SIGUSR1'],
            ['Graceful Shutdown',        'stop_hospital.sh terminates processes, cleans FIFOs, prints summary.',                      '[5/5] Final Ward Status Summary...\nTotal Patients Served: 20'],
          ],
          [2400, 3400, 3560]
        ),

        new Paragraph({ children: [new PageBreak()] }),

        // ── 8. VALGRIND ───────────────────────────────────────────────────
        h1('8. Valgrind Memory Analysis'),
        p('The daemon was analysed with Valgrind\'s Memcheck tool to verify zero memory leaks across shared memory, thread pools, and queue structures. All 24 heap allocations were freed before process exit.'),
        pEmpty(),
        codeBlock([
          '$ valgrind --tool=memcheck --leak-check=full --show-leak-kinds=all ./admissions_manager --strategy best',
          '==28194== Memcheck, a memory error detector',
          '==28194== Copyright (C) 2002-2022, and GNU GPL\'d, by Julian Seward et al.',
          '==28194== Using Valgrind-3.18.1 and LibVEX',
          '==28194== Command: ./admissions_manager --strategy best',
          '',
          '[2026-05-08 13:48:32] === Admissions Manager Starting (strategy=BEST_FIT) ===',
          '...',
          '==28194== Process terminating with default action of signal 15 (SIGTERM)',
          '',
          '==28194== HEAP SUMMARY:',
          '==28194==     in use at exit: 0 bytes in 0 blocks',
          '==28194==   total heap usage: 24 allocs, 24 frees, 4,096 bytes allocated',
          '',
          '==28194== All heap blocks were freed -- no leaks are possible',
          '',
          '==28194== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)',
        ]),

        new Paragraph({ children: [new PageBreak()] }),

        // ── 9. CHALLENGES ─────────────────────────────────────────────────
        h1('9. Challenges & Lessons Learned'),

        h2('9.1 Race Conditions in Bed Mapping'),
        p('Two nurse threads attempting to coalesce freed memory blocks simultaneously caused segmentation faults in early builds.'),
        p('Solution: A strict pthread_mutex_t lock was enforced around the entire allocate_bed and free_bed routines, ensuring only one thread modifies the BedMap at a time.'),

        h2('9.2 Semaphore vs. Condition Variable Semantics'),
        p('Correctly partitioning the roles of counting semaphores and condition variables was initially confusing.'),
        p('Solution: Ward capacity is gated by counting semaphores (sem_t) representing physical slot counts. Condition variables (pthread_cond_t) are reserved for waiting on fragmented memory blocks to coalesce before retrying allocation.'),

        h2('9.3 Zombie Process Accumulation'),
        p('Rapidly forking patient_simulator processes during stress tests left zombie entries in the process table when SIGCHLD was not handled.'),
        p('Solution: A robust SIGCHLD handler calling waitpid(-1, NULL, WNOHANG) in a loop was installed, asynchronously reaping all completed children.'),

        new Paragraph({ children: [new PageBreak()] }),

        // ── 10. CONTRIBUTIONS ─────────────────────────────────────────────
        h1('10. Individual Contributions'),
        makeTable(
          ['Group Member', 'Student ID', 'Contributions'],
          [
            ['Muhammad Abdullah Khan', '24F-0626', 'Phase 1 (Bash Scripts, Makefiles), Phase 2 (Process Forking, FIFOs), Report Documentation.'],
            ['Muhammad Zunair Haider', '24F-590',  'Phase 3 (POSIX Threads, Mutexes, Semaphore bounded-buffers), Debugging Race Conditions.'],
            ['Waleed bin Nasir',       '24F-0516', 'Phase 4 (Memory Allocator \u2014 Best/First/Worst-Fit, Coalescing, Paging, Valgrind Testing).'],
          ],
          [2800, 1600, 4960]
        ),

        pEmpty(), pEmpty(),
        new Paragraph({
          alignment: AlignmentType.CENTER,
          border: { top: { style: BorderStyle.SINGLE, size: 4, color: C.codeBdr, space: 4 } },
          spacing: { before: 200 },
          children: [new TextRun({ text: 'End of Report \u2014 CL2006 Operating Systems Lab \u2014 May 2026', font: 'Arial', size: 18, color: C.slate, italics: true })]
        }),
      ]
    }
  ]
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync('/home/claude/Hospital_Triage_Project_Report.docx', buf);
  console.log('Document written successfully.');
});