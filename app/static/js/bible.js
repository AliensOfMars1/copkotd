
(() => {
    'use strict';

    const API = 'https://bible.helloao.org/api';

    // =====================================================
    // THE 66 BOOKS USED BY THE CHURCH
    // GENESIS TO REVELATION
    // =====================================================

    const CANONICAL_BOOK_ORDER = [
        'GEN', 'EXO', 'LEV', 'NUM', 'DEU',
        'JOS', 'JDG', 'RUT',
        '1SA', '2SA', '1KI', '2KI',
        '1CH', '2CH', 'EZR', 'NEH', 'EST',
        'JOB', 'PSA', 'PRO', 'ECC', 'SNG',
        'ISA', 'JER', 'LAM', 'EZK', 'DAN',
        'HOS', 'JOL', 'AMO', 'OBA', 'JON',
        'MIC', 'NAM', 'HAB', 'ZEP', 'HAG',
        'ZEC', 'MAL',

        'MAT', 'MRK', 'LUK', 'JHN', 'ACT',
        'ROM', '1CO', '2CO', 'GAL', 'EPH',
        'PHP', 'COL', '1TH', '2TH', '1TI',
        '2TI', 'TIT', 'PHM', 'HEB', 'JAS',
        '1PE', '2PE', '1JN', '2JN', '3JN',
        'JUD', 'REV'
    ];

    const CANONICAL_BOOKS = new Set(CANONICAL_BOOK_ORDER);


    // =====================================================
    // STATE
    // =====================================================

    const state = {
        version: '',
        books: [],
        bookIndex: 0,
        chapter: 1,
        fontSize: 1.13,
        versions: {},
        chapterData: null,
        selectedVerse: null,
        onlyVerse: false,
        expanded: false,
        visibleVerses: 7
    };


    // =====================================================
    // ELEMENTS
    // =====================================================

    const $ = id => document.getElementById(id);

    const version = $('bible-version');
    const book = $('bible-book');
    const chapter = $('bible-chapter');
    const verse = $('bible-verse');

    const onlyVerseCheckbox = $('bible-only-verse');

    const body = $('bible-text');
    const status = $('bible-status');
    const title = $('bible-passage-title');
    const credit = $('bible-translation-credit');
    const results = $('bible-search-results');

    const viewMoreButton = $('bible-view-more');

    const prevButton = $('bible-prev');
    const nextButton = $('bible-next');

    const searchForm = $('bible-search-form');
    const searchInput = $('bible-search-input');

    const fontDecrease = $('font-decrease');
    const fontIncrease = $('font-increase');


    // =====================================================
    // STATUS MESSAGE
    // =====================================================

    const say = (message, error = false) => {

        if (!status) return;

        status.textContent = message || '';

        status.classList.toggle('is-error', error);

    };


    // =====================================================
    // FETCH JSON
    // =====================================================

    async function json(url) {

        const response = await fetch(url);

        if (!response.ok) {

            throw new Error(
                `Scripture service returned ${response.status}`
            );

        }

        return response.json();

    }


    // =====================================================
    // BOOK HELPERS
    // =====================================================

    const bookName = b =>

        b.name ||
        b.commonName ||
        b.longName ||
        b.abbreviation ||
        b.id;


    const bookId = b =>

        String(
            b.id ||
            b.abbreviation ||
            ''
        ).trim().toUpperCase();


    const count = b => {

        if (Array.isArray(b.chapters)) {

            return b.chapters.length;

        }

        return Number(

            b.numberOfChapters ||
            b.chapterCount ||
            b.chaptersCount ||
            0

        );

    };


    const norm = value =>

        String(value || '')

            .toLowerCase()

            .replace(/[^a-z0-9]/g, '');


    // =====================================================
    // BUILD SELECT OPTIONS
    // =====================================================

    function options(node, items, selected) {

        if (!node) return;

        node.replaceChildren();

        items.forEach(item => {

            const option = document.createElement('option');

            option.value = item.value;

            option.textContent = item.label;

            if (
                String(item.value) === String(selected)
            ) {

                option.selected = true;

            }

            node.appendChild(option);

        });

    }


    // =====================================================
    // CONVERT API CONTENT TO TEXT
    // =====================================================

    function flatten(value) {

        if (

            typeof value === 'string' ||
            typeof value === 'number'

        ) {

            return String(value);

        }

        if (Array.isArray(value)) {

            return value.map(flatten).join('');

        }

        if (!value || typeof value !== 'object') {

            return '';

        }

        if (typeof value.text === 'string') {

            return value.text;

        }

        if (typeof value.value === 'string') {

            return value.value;

        }

        if (Array.isArray(value.content)) {

            return value.content.map(flatten).join('');

        }

        return '';

    }


    // =====================================================
    // EXTRACT VERSES FROM API RESPONSE
    // =====================================================

    function verses(data) {

        const content = data.chapter?.content;

        if (Array.isArray(content)) {

            return content

                .filter(item =>
                    item && item.type === 'verse'
                )

                .map((item, index) => ({

                    n: Number(
                        item.number ||
                        item.verseNumber ||
                        index + 1
                    ),

                    t: flatten(
                        item.content ??
                        item.text ??
                        item
                    )

                }))

                .filter(item => item.t.trim());

        }


        const list =

            data.verses ||
            data.chapter?.verses ||
            [];


        return list

            .map((item, index) => ({

                n: Number(
                    item.verseNumber ||
                    item.number ||
                    index + 1
                ),

                t: flatten(
                    item.content ??
                    item.text ??
                    item
                )

            }))

            .filter(item => item.t.trim());

    }


    // =====================================================
    // POPULATE VERSE SELECTOR
    // =====================================================

    function populateVerses(list) {

        if (!verse) return;

        const items = [

            {
                value: '',
                label: 'All verses'
            },

            ...list.map(item => ({

                value: item.n,

                label: `Verse ${item.n}`

            }))

        ];


        options(

            verse,

            items,

            state.selectedVerse ?? ''

        );


        verse.disabled = list.length === 0;

    }


    // =====================================================
    // UPDATE VIEW MORE BUTTON
    // =====================================================

    function updateViewMore(
        shouldCollapse,
        totalVerses,
        visibleCount
    ) {

        if (!viewMoreButton) return;

        if (!shouldCollapse) {

            viewMoreButton.hidden = true;

            viewMoreButton.setAttribute(
                'aria-expanded',
                'false'
            );

            return;

        }


        viewMoreButton.hidden = false;

        viewMoreButton.setAttribute(
            'aria-expanded',
            String(state.expanded)
        );


        if (state.expanded) {

            viewMoreButton.textContent = 'Show Less ↑';

        } else {

            const remaining =
                totalVerses - visibleCount;

            viewMoreButton.textContent =
                `View More ↓ (${remaining} more verses)`;

        }

    }


    // =====================================================
    // RENDER SCRIPTURE WITH COLLAPSIBLE READING
    // =====================================================

    function render(data) {

        if (!body) return;

        body.replaceChildren();


        const list = verses(data);


        if (!list.length) {

            body.textContent =
                'This chapter could not be displayed.';

            if (viewMoreButton) {
                viewMoreButton.hidden = true;
            }

            return;

        }


        // SHOW SELECTED VERSE ONLY

        let displayedVerses = list;


        if (

            state.onlyVerse &&
            state.selectedVerse !== null

        ) {

            displayedVerses = list.filter(

                item =>
                    item.n === Number(state.selectedVerse)

            );

        }


        if (!displayedVerses.length) {

            body.textContent =
                'Please select a verse to display.';

            if (viewMoreButton) {
                viewMoreButton.hidden = true;
            }

            return;

        }


        // DETERMINE IF THE CHAPTER NEEDS COLLAPSING

        const shouldCollapse =

            !state.onlyVerse &&
            displayedVerses.length > state.visibleVerses;


        // DETERMINE WHICH VERSES TO DISPLAY

        const visibleList =

            shouldCollapse && !state.expanded

                ? displayedVerses.slice(
                    0,
                    state.visibleVerses
                )

                : displayedVerses;


        // CREATE PARAGRAPH

        const paragraph = document.createElement('p');


        visibleList.forEach(item => {

            const span = document.createElement('span');

            span.className = 'bible-verse';


            // HIGHLIGHT SELECTED VERSE

            if (

                state.selectedVerse !== null &&
                item.n === Number(state.selectedVerse)

            ) {

                span.classList.add('verse-highlight');

            }


            // VERSE NUMBER

            const number = document.createElement('sup');

            number.className = 'verse-number';

            number.textContent = item.n;


            // VERSE TEXT

            span.append(

                number,

                document.createTextNode(item.t + ' ')

            );


            paragraph.appendChild(span);

        });


        body.appendChild(paragraph);


        // UPDATE VIEW MORE BUTTON

        updateViewMore(

            shouldCollapse,

            displayedVerses.length,

            visibleList.length

        );


        // SCROLL TO SELECTED VERSE WHEN VISIBLE

        if (state.selectedVerse !== null) {

            const highlighted =
                body.querySelector('.verse-highlight');

            if (highlighted) {

                highlighted.scrollIntoView({

                    behavior: 'smooth',

                    block: 'center'

                });

            }

        }

    }


    // =====================================================
    // LOAD ONLY THE 66 CANONICAL BIBLE BOOKS
    // =====================================================

    async function loadBooks() {

        say('Loading Bible books…');


        const data = await json(

            `${API}/${state.version}/books.json`

        );


        const apiBooks = Array.isArray(data.books)

            ? data.books

            : Array.isArray(data)

                ? data

                : [];


        if (!apiBooks.length) {

            throw new Error(
                'No books returned for this translation'
            );

        }


        // FILTER OUT ALL BOOKS OUTSIDE GENESIS TO REVELATION

        state.books = apiBooks.filter(item => {

            const id = bookId(item);

            return (

                CANONICAL_BOOKS.has(id) &&
                item.isApocryphal !== true

            );

        });


        // ARRANGE BOOKS IN THE CORRECT BIBLICAL ORDER

        state.books.sort((a, b) => {

            const idA = bookId(a);

            const idB = bookId(b);

            return (

                CANONICAL_BOOK_ORDER.indexOf(idA) -

                CANONICAL_BOOK_ORDER.indexOf(idB)

            );

        });


        if (!state.books.length) {

            throw new Error(

                'No recognised books from Genesis to Revelation were found for this translation.'

            );

        }


        // POPULATE BOOK SELECTOR

        options(

            book,

            state.books.map((item, index) => ({

                value: index,

                label: bookName(item)

            })),

            0

        );


        book.disabled = false;


        // START WITH GENESIS

        state.bookIndex = 0;

        await selectBook(0, 1);

    }


    // =====================================================
    // SELECT A BOOK
    // =====================================================

    async function selectBook(

        index,

        chapterNumber = 1,

        selectedVerse = null

    ) {

        state.bookIndex = Number(index);

        const selectedBook =
            state.books[state.bookIndex];


        if (!selectedBook) return;


        state.selectedVerse = selectedVerse;

        state.expanded = selectedVerse !== null;

        state.chapterData = null;


        options(

            chapter,

            Array.from(

                { length: count(selectedBook) },

                (_, index) => ({

                    value: index + 1,

                    label: `Chapter ${index + 1}`

                })

            ),

            chapterNumber

        );


        chapter.disabled = false;


        if (book) {
            book.value = String(state.bookIndex);
        }


        await loadChapter(

            chapterNumber,

            selectedVerse

        );

    }


    // =====================================================
    // LOAD A CHAPTER
    // =====================================================

    async function loadChapter(

        chapterNumber,

        highlight = null

    ) {

        const selectedBook =
            state.books[state.bookIndex];


        if (!selectedBook) return;


        state.chapter = Number(chapterNumber);

        state.selectedVerse = highlight;

        state.chapterData = null;


        // START EACH CHAPTER IN COMPACT MODE.
        // REFERENCE SEARCHES WITH A VERSE OPEN THE CHAPTER.

        state.expanded = highlight !== null;


        say('Loading Scripture…');


        body.innerHTML =
            '<p class="bible-loading">Loading this chapter…</p>';


        if (viewMoreButton) {

            viewMoreButton.hidden = true;

            viewMoreButton.setAttribute(
                'aria-expanded',
                'false'
            );

        }


        if (results) {

            results.hidden = true;

            results.replaceChildren();

        }


        if (verse) {

            verse.disabled = true;

            options(

                verse,

                [
                    {
                        value: '',
                        label: 'Loading verses…'
                    }
                ],

                ''

            );

        }


        try {

            const selectedId =

                selectedBook.id ||
                selectedBook.abbreviation;


            const data = await json(

                `${API}/${state.version}/${selectedId}/${state.chapter}.json`

            );


            state.chapterData = data;


            const list = verses(data);


            // CLEAR INVALID VERSE SELECTION

            if (

                state.selectedVerse !== null &&

                !list.some(

                    item =>
                        item.n === Number(state.selectedVerse)

                )

            ) {

                state.selectedVerse = null;

                state.expanded = false;

            }


            // UPDATE VERSE DROPDOWN

            populateVerses(list);


            if (verse) {

                verse.value =
                    state.selectedVerse ?? '';

            }


            // DISPLAY SCRIPTURE

            render(data);


            // UPDATE HEADING

            title.textContent =

                `${bookName(selectedBook)} ${state.chapter}`;


            // UPDATE TRANSLATION CREDIT

            credit.textContent =

                data.translation?.licenseNotice ||

                data.translation?.name ||

                data.translationName ||

                state.versions[state.version]?.name ||

                '';


            chapter.value = String(state.chapter);


            say('');


            // PREVIOUS CHAPTER BUTTON

            if (prevButton) {

                prevButton.disabled =

                    state.bookIndex === 0 &&
                    state.chapter === 1;

            }


            // NEXT CHAPTER BUTTON

            if (nextButton) {

                nextButton.disabled =

                    state.bookIndex === state.books.length - 1 &&

                    state.chapter >= count(selectedBook);

            }


        } catch (error) {

            console.error('Bible chapter loading error:', error);

            say(

                `${error.message}. Please check your connection and try again.`,

                true

            );


            body.textContent =
                'This chapter is temporarily unavailable.';


            if (verse) {
                verse.disabled = true;
            }


            if (viewMoreButton) {
                viewMoreButton.hidden = true;
            }

        }

    }


    // =====================================================
    // CHANGE BIBLE TRANSLATION
    // =====================================================

    async function changeVersion(selectedVersion) {

        state.version = selectedVersion;

        state.bookIndex = 0;

        state.chapter = 1;

        state.selectedVerse = null;

        state.chapterData = null;

        state.expanded = false;


        book.disabled = true;

        chapter.disabled = true;


        if (verse) {

            verse.disabled = true;

            options(

                verse,

                [
                    {
                        value: '',
                        label: 'All verses'
                    }
                ],

                ''

            );

        }


        if (viewMoreButton) {
            viewMoreButton.hidden = true;
        }


        try {

            await loadBooks();

        } catch (error) {

            console.error('Bible book loading error:', error);

            say(

                `${error.message}. This translation may not be available right now.`,

                true

            );

        }

    }


    // =====================================================
    // PARSE BIBLE REFERENCE
    // EXAMPLES:
    // John 3:16
    // Genesis 1
    // 1 Corinthians 13:4
    // =====================================================

    function parseRef(query) {

        const match = query.trim().match(

            /^(.+?)\s+(\d+)(?::(\d+)(?:\s*[-–]\s*\d+)?)?$/

        );


        if (!match) return null;


        const wanted = norm(match[1]);


        const index = state.books.findIndex(item => {

            const names = [

                item.name,
                item.longName,
                item.commonName,
                item.abbreviation,
                item.id

            ];


            return names

                .map(norm)

                .some(name =>

                    name &&

                    (

                        name === wanted ||

                        name.startsWith(wanted) ||

                        wanted.startsWith(name)

                    )

                );

        });


        if (index < 0) return null;


        return {

            index,

            chapter: Number(match[2]),

            verse: match[3]

                ? Number(match[3])

                : null

        };

    }


    // =====================================================
    // SEARCH WORDS OR PHRASES IN SELECTED BOOK
    // =====================================================

    async function searchBook(query) {

        const selectedBook =
            state.books[state.bookIndex];


        if (!selectedBook) return;


        const needle = query.toLocaleLowerCase();

        const hits = [];


        say(`Searching ${bookName(selectedBook)}…`);


        results.hidden = false;

        results.replaceChildren();


        const heading =
            document.createElement('h3');


        heading.textContent =
            `Search results for “${query}”`;


        results.appendChild(heading);


        for (

            let chapterNumber = 1;

            chapterNumber <= count(selectedBook);

            chapterNumber++

        ) {

            try {

                const selectedId =

                    selectedBook.id ||
                    selectedBook.abbreviation;


                const data = await json(

                    `${API}/${state.version}/${selectedId}/${chapterNumber}.simple.json`

                );


                verses(data).forEach(item => {

                    if (

                        item.t.toLocaleLowerCase().includes(needle)

                    ) {

                        hits.push({

                            chapter: chapterNumber,

                            verse: item.n,

                            text: item.t

                        });

                    }

                });


            } catch (error) {

                // CONTINUE SEARCHING REMAINING CHAPTERS.

                console.warn(

                    `Could not search chapter ${chapterNumber}:`,

                    error

                );

            }


            if (hits.length >= 80) break;

        }


        // NO RESULTS

        if (!hits.length) {

            const message =
                document.createElement('p');


            message.textContent =

                'No matches found in this book. Try another word or phrase.';


            results.appendChild(message);


        } else {


            // DISPLAY RESULTS

            hits.slice(0, 80).forEach(hit => {

                const button =
                    document.createElement('button');


                button.type = 'button';


                button.textContent =

                    `${bookName(selectedBook)} ${hit.chapter}:${hit.verse} — ${hit.text}`;


                button.addEventListener('click', async () => {

                    await loadChapter(

                        hit.chapter,

                        hit.verse

                    );

                });


                results.appendChild(button);

            });

        }


        say(

            `${hits.length} match${hits.length === 1 ? '' : 'es'} found in ${bookName(selectedBook)}.`

        );

    }


    // =====================================================
    // TRANSLATION SELECTOR
    // =====================================================

    if (version) {

        version.addEventListener('change', event => {

            changeVersion(event.target.value);

        });

    }


    // =====================================================
    // BOOK SELECTOR
    // =====================================================

    if (book) {

        book.addEventListener('change', event => {

            selectBook(event.target.value, 1);

        });

    }


    // =====================================================
    // CHAPTER SELECTOR
    // =====================================================

    if (chapter) {

        chapter.addEventListener('change', event => {

            loadChapter(event.target.value);

        });

    }


    // =====================================================
    // VERSE SELECTOR
    // =====================================================

    if (verse) {

        verse.addEventListener('change', () => {

            if (!state.chapterData) return;


            const selectedValue = verse.value;


            state.selectedVerse =

                selectedValue === ''

                    ? null

                    : Number(selectedValue);


            // EXPAND WHEN SELECTING A VERSE SO THAT
            // THE SELECTED VERSE IS VISIBLE.

            state.expanded =
                state.selectedVerse !== null;


            render(state.chapterData);


            if (state.selectedVerse !== null) {

                say(

                    `Selected ${bookName(state.books[state.bookIndex])} ${state.chapter}:${state.selectedVerse}.`

                );

            } else {

                say('Showing the complete chapter.');

            }

        });

    }


    // =====================================================
    // SHOW SELECTED VERSE ONLY CHECKBOX
    // =====================================================

    if (onlyVerseCheckbox) {

        onlyVerseCheckbox.addEventListener('change', () => {

            state.onlyVerse =
                onlyVerseCheckbox.checked;


            if (!state.chapterData) return;


            if (

                state.onlyVerse &&

                state.selectedVerse === null

            ) {

                say('Please select a verse first.');

                render(state.chapterData);

                return;

            }


            // WHEN RETURNING TO THE FULL CHAPTER,
            // EXPAND IF NECESSARY TO PRESERVE THE SELECTED VERSE.

            state.expanded =

                !state.onlyVerse &&
                state.selectedVerse !== null;


            render(state.chapterData);


            if (state.onlyVerse) {

                say('Showing only the selected verse.');

            } else {

                say('Showing the complete chapter.');

            }

        });

    }


    // =====================================================
    // VIEW MORE / SHOW LESS
    // =====================================================

    if (viewMoreButton) {

        viewMoreButton.addEventListener('click', () => {

            state.expanded = !state.expanded;


            if (state.chapterData) {

                render(state.chapterData);

            }


            // KEEP THE READING AREA IN VIEW AFTER COLLAPSING.

            if (!state.expanded) {

                body.scrollIntoView({

                    behavior: 'smooth',

                    block: 'start'

                });

            }

        });

    }


    // =====================================================
    // SEARCH FORM
    // =====================================================

    if (searchForm && searchInput) {

        searchForm.addEventListener(

            'submit',

            async event => {

                event.preventDefault();


                const query =
                    searchInput.value.trim();


                if (!query) return;


                const reference = parseRef(query);


                if (reference) {

                    await selectBook(

                        reference.index,

                        reference.chapter,

                        reference.verse

                    );

                } else {

                    await searchBook(query);

                }

            }

        );

    }


    // =====================================================
    // DECREASE TEXT SIZE
    // =====================================================

    if (fontDecrease) {

        fontDecrease.addEventListener('click', () => {

            state.fontSize = Math.max(

                0.9,

                state.fontSize - 0.08

            );


            body.style.setProperty(

                '--verse-size',

                `${state.fontSize}rem`

            );

        });

    }


    // =====================================================
    // INCREASE TEXT SIZE
    // =====================================================

    if (fontIncrease) {

        fontIncrease.addEventListener('click', () => {

            state.fontSize = Math.min(

                1.65,

                state.fontSize + 0.08

            );


            body.style.setProperty(

                '--verse-size',

                `${state.fontSize}rem`

            );

        });

    }


    // =====================================================
    // PREVIOUS CHAPTER
    // =====================================================

    if (prevButton) {

        prevButton.addEventListener('click', () => {

            if (state.chapter > 1) {

                loadChapter(state.chapter - 1);

            } else if (state.bookIndex > 0) {

                const previousBook =
                    state.books[state.bookIndex - 1];


                selectBook(

                    state.bookIndex - 1,

                    count(previousBook)

                );

            }

        });

    }


    // =====================================================
    // NEXT CHAPTER
    // =====================================================

    if (nextButton) {

        nextButton.addEventListener('click', () => {

            const selectedBook =
                state.books[state.bookIndex];


            if (!selectedBook) return;


            if (

                state.chapter < count(selectedBook)

            ) {

                loadChapter(state.chapter + 1);

            } else if (

                state.bookIndex < state.books.length - 1

            ) {

                selectBook(

                    state.bookIndex + 1,

                    1

                );

            }

        });

    }


    // =====================================================
    // LOAD AVAILABLE TRANSLATIONS FROM API
    // =====================================================

    async function initialiseVersions() {

        try {

            say('Checking available Bible translations…');


            const catalog = await json(

                `${API}/available_translations.json`

            );


            const list = catalog.translations || [];


            const find = predicate =>
                list.find(predicate);


            // KING JAMES VERSION

            const kjv = find(item =>

                String(item.id || '').toUpperCase() === 'KJV' ||

                /king james version/i.test(

                    item.name || item.englishName || ''

                )

            );


            // AKUAPEM TWI

            const akuapem = find(item =>

                /akuapem/i.test(

                    `${item.name || ''} ${item.englishName || ''}`

                )

            );


            // ASANTE TWI

            const asante = find(item =>

                /asante/i.test(

                    `${item.name || ''} ${item.englishName || ''}`

                )

            );


            const choices = [];


            if (kjv) {

                state.versions[kjv.id] = kjv;

                choices.push({

                    value: kjv.id,

                    label: 'English (King James Version)'

                });

            }


            if (akuapem) {

                state.versions[akuapem.id] = akuapem;

                choices.push({

                    value: akuapem.id,

                    label: 'Twi (Akuapem)'

                });

            }


            if (asante) {

                state.versions[asante.id] = asante;

                choices.push({

                    value: asante.id,

                    label: 'Twi (Asante)'

                });

            }


            if (!choices.length) {

                throw new Error(

                    'The requested translations were not found in the provider catalogue.'

                );

            }


            options(

                version,

                choices,

                choices[0].value

            );


            // INFORM USER ABOUT MISSING TRANSLATIONS

            if (choices.length < 3) {

                const missing = [];


                if (!akuapem) {
                    missing.push('Akuapem Twi');
                }


                if (!asante) {
                    missing.push('Asante Twi');
                }


                if (missing.length) {

                    say(

                        `${missing.join(' and ')} not currently listed by the Scripture provider.`

                    );

                }

            }


            await changeVersion(choices[0].value);


        } catch (error) {

            console.error('Bible initialisation error:', error);

            say(

                `Could not load the Bible translation list: ${error.message}`,

                true

            );

        }

    }


    // =====================================================
    // START THE BIBLE READER
    // =====================================================

    initialiseVersions();

})();
