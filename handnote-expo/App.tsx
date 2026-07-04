import { useMemo, useState } from 'react';
import {
  Alert,
  KeyboardAvoidingView,
  Modal,
  Platform,
  Pressable,
  ScrollView,
  StatusBar,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { StatusBar as ExpoStatusBar } from 'expo-status-bar';
import { DEFINITIONS } from './src/data/definitions';
import { WORDS } from './src/data/words';

const themes = {
  night: {
    name: 'Night',
    background: '#070b16',
    card: '#0d1326',
    cardSoft: '#11182e',
    text: '#f5f7fb',
    muted: '#9aa5bd',
    border: 'rgba(255,255,255,0.08)',
    accent: '#4f8cff',
    accentSoft: '#1b2c55',
    chip: '#16203b',
  },
  paper: {
    name: 'Paper',
    background: '#f2efe8',
    card: '#fffdf7',
    cardSoft: '#f8f4eb',
    text: '#1a1d24',
    muted: '#646b78',
    border: 'rgba(20,20,20,0.08)',
    accent: '#2962ff',
    accentSoft: '#dbe6ff',
    chip: '#eef3ff',
  },
  forest: {
    name: 'Forest',
    background: '#07130f',
    card: '#0d1d17',
    cardSoft: '#11271e',
    text: '#f3fbf7',
    muted: '#9ab5ab',
    border: 'rgba(255,255,255,0.08)',
    accent: '#4dd4a7',
    accentSoft: '#14362b',
    chip: '#13251e',
  },
} as const;

type ThemeKey = keyof typeof themes;

function getPrefix(text: string) {
  const words = text.trim().split(/\s+/).filter(Boolean);
  return words.length ? words[words.length - 1].replace(/[^a-zA-Z]/g, '').toLowerCase() : '';
}

function getFirstWord(text: string) {
  const paragraphs = text.split(/\n+/).map((part) => part.trim()).filter(Boolean);
  if (!paragraphs.length) {
    return '';
  }

  const first = paragraphs[paragraphs.length - 1].split(/\s+/)[0] ?? '';
  return first.replace(/[^a-zA-Z]/g, '').toLowerCase();
}

function replaceLastWord(text: string, replacement: string) {
  const trimmed = text.replace(/\s+$/, '');
  const lastSpace = trimmed.lastIndexOf(' ');
  if (lastSpace === -1) {
    return `${replacement} `;
  }
  return `${trimmed.slice(0, lastSpace + 1)}${replacement} `;
}

function buildOutline(seed: string) {
  return [
    `Topic: ${seed || 'study notes'}`,
    '',
    '1. Definition',
    '2. Key principles',
    '3. Important examples',
    '4. Real-world applications',
    '5. Summary',
  ].join('\n');
}

export default function App() {
  const [note, setNote] = useState('');
  const [themeKey, setThemeKey] = useState<ThemeKey>('night');
  const [lineSpacing, setLineSpacing] = useState(1.55);
  const [fontSize, setFontSize] = useState(18);
  const [definition, setDefinition] = useState('Start typing to see a definition.');
  const [settingsVisible, setSettingsVisible] = useState(false);

  const theme = themes[themeKey];
  const prefix = getPrefix(note);

  const suggestions = useMemo(() => {
    if (!prefix) {
      return WORDS.slice(0, 6);
    }

    return WORDS.filter((word) => word.startsWith(prefix)).slice(0, 8);
  }, [prefix]);

  const wordCount = useMemo(() => note.trim().split(/\s+/).filter(Boolean).length, [note]);

  const applySuggestion = (word: string) => {
    setNote((current) => replaceLastWord(current, word));
  };

  const defineFirstWord = () => {
    const word = getFirstWord(note);
    if (!word) {
      setDefinition('No text to define yet.');
      return;
    }

    const meaning = DEFINITIONS[word] ?? 'No offline definition is stored for this word yet.';
    setDefinition(`${word}: ${meaning}`);
  };

  const expandNote = () => {
    const seed = note.trim().split(/\n+/).filter(Boolean).slice(-1)[0] ?? 'study skills';
    setNote((current) => `${current}${current ? '\n\n' : ''}${buildOutline(seed.slice(0, 40))}`);
  };

  const fillToLines = () => {
    if (!note.trim()) {
      Alert.alert('Nothing to render', 'Type a note first, then press Fill.');
      return;
    }

    const wrapped = note
      .split(/\s+/)
      .reduce<string[]>((lines, word) => {
        const current = lines[lines.length - 1] ?? '';
        if ((current + ' ' + word).trim().length > 34) {
          lines.push(word);
        } else if (current) {
          lines[lines.length - 1] = `${current} ${word}`;
        } else {
          lines.push(word);
        }
        return lines;
      }, [])
      .join('\n');

    setDefinition('Rendered note into a compact line view.');
    setNote(wrapped);
  };

  return (
    <SafeAreaView style={[styles.safe, { backgroundColor: theme.background }]}> 
      <StatusBar style={themeKey === 'paper' ? 'dark' : 'light'} />
      <ExpoStatusBar style={themeKey === 'paper' ? 'dark' : 'light'} />
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={styles.flex}>
        <View style={styles.flex}>
          <View style={[styles.header, { borderBottomColor: theme.border }]}> 
            <View style={styles.headerTextWrap}>
              <Text style={[styles.appTitle, { color: theme.text }]}>HandNote</Text>
              <Text style={[styles.appSubtitle, { color: theme.muted }]}>React Native port</Text>
            </View>
            <Pressable style={[styles.menuButton, { backgroundColor: theme.accent }]} onPress={() => setSettingsVisible(true)}>
              <Text style={styles.menuButtonText}>Settings</Text>
            </Pressable>
          </View>

          <ScrollView contentContainerStyle={styles.scrollContent} keyboardShouldPersistTaps="handled">
            <View style={[styles.hero, { backgroundColor: theme.card, borderColor: theme.border }]}> 
              <View style={styles.heroRow}>
                <View>
                  <Text style={[styles.heroLabel, { color: theme.muted }]}>Current theme</Text>
                  <Text style={[styles.heroValue, { color: theme.text }]}>{theme.name}</Text>
                </View>
                <View>
                  <Text style={[styles.heroLabel, { color: theme.muted }]}>Words</Text>
                  <Text style={[styles.heroValue, { color: theme.text }]}>{wordCount}</Text>
                </View>
              </View>
            </View>

            <View style={[styles.editorCard, { backgroundColor: theme.card, borderColor: theme.border }]}> 
              <View style={styles.sectionHeader}>
                <Text style={[styles.sectionTitle, { color: theme.text }]}>Note</Text>
                <Text style={[styles.sectionHint, { color: theme.muted }]}>Type, then use the chips below</Text>
              </View>
              <TextInput
                value={note}
                onChangeText={setNote}
                placeholder="Write your note here..."
                placeholderTextColor={theme.muted}
                multiline
                scrollEnabled={false}
                style={[
                  styles.editor,
                  {
                    color: theme.text,
                    backgroundColor: theme.cardSoft,
                    borderColor: theme.border,
                    fontSize,
                    lineHeight: Math.round(fontSize * lineSpacing),
                  },
                ]}
              />
              <View style={styles.chipsWrap}>
                <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chipsScroll}>
                  {suggestions.map((item) => (
                    <Pressable key={item} style={[styles.chip, { backgroundColor: theme.chip, borderColor: theme.border }]} onPress={() => applySuggestion(item)}>
                      <Text style={[styles.chipText, { color: theme.text }]}>{item}</Text>
                    </Pressable>
                  ))}
                </ScrollView>
              </View>
            </View>

            <View style={styles.actionsRow}>
              <Pressable style={[styles.actionButton, { backgroundColor: theme.accent }]} onPress={fillToLines}>
                <Text style={styles.actionText}>Fill</Text>
              </Pressable>
              <Pressable style={[styles.actionButton, { backgroundColor: theme.accentSoft }]} onPress={defineFirstWord}>
                <Text style={[styles.actionText, { color: theme.accent }]}>Define</Text>
              </Pressable>
              <Pressable style={[styles.actionButton, { backgroundColor: theme.card }]} onPress={expandNote}>
                <Text style={[styles.actionText, { color: theme.text }]}>Expand</Text>
              </Pressable>
            </View>

            <View style={[styles.definitionCard, { backgroundColor: theme.card, borderColor: theme.border }]}> 
              <Text style={[styles.sectionTitle, { color: theme.text }]}>Definition</Text>
              <Text style={[styles.definitionText, { color: theme.muted }]}>{definition}</Text>
            </View>
          </ScrollView>
        </View>
      </KeyboardAvoidingView>

      <Modal visible={settingsVisible} transparent animationType="slide" onRequestClose={() => setSettingsVisible(false)}>
        <View style={styles.modalBackdrop}>
          <View style={[styles.modalSheet, { backgroundColor: theme.card, borderColor: theme.border }]}> 
            <View style={styles.sheetHandle} />
            <Text style={[styles.modalTitle, { color: theme.text }]}>Settings</Text>
            <Text style={[styles.modalCaption, { color: theme.muted }]}>Tune the mobile preview without leaving the screen.</Text>

            <Text style={[styles.optionLabel, { color: theme.text }]}>Theme</Text>
            <View style={styles.themeRow}>
              {Object.entries(themes).map(([key, item]) => (
                <Pressable
                  key={key}
                  style={[
                    styles.themePill,
                    {
                      backgroundColor: themeKey === key ? theme.accent : theme.chip,
                      borderColor: theme.border,
                    },
                  ]}
                  onPress={() => setThemeKey(key as ThemeKey)}
                >
                  <Text style={{ color: themeKey === key ? '#ffffff' : theme.text }}>{item.name}</Text>
                </Pressable>
              ))}
            </View>

            <Text style={[styles.optionLabel, { color: theme.text }]}>Font size</Text>
            <View style={styles.sliderRow}>
              {[16, 18, 20].map((size) => (
                <Pressable
                  key={size}
                  style={[styles.sliderButton, { backgroundColor: fontSize === size ? theme.accent : theme.chip, borderColor: theme.border }]}
                  onPress={() => setFontSize(size)}
                >
                  <Text style={{ color: fontSize === size ? '#ffffff' : theme.text }}>{size}</Text>
                </Pressable>
              ))}
            </View>

            <Text style={[styles.optionLabel, { color: theme.text }]}>Line spacing</Text>
            <View style={styles.sliderRow}>
              {[1.35, 1.55, 1.75].map((value) => (
                <Pressable
                  key={value}
                  style={[styles.sliderButton, { backgroundColor: lineSpacing === value ? theme.accent : theme.chip, borderColor: theme.border }]}
                  onPress={() => setLineSpacing(value)}
                >
                  <Text style={{ color: lineSpacing === value ? '#ffffff' : theme.text }}>{value.toFixed(2)}</Text>
                </Pressable>
              ))}
            </View>

            <Pressable style={[styles.closeButton, { backgroundColor: theme.accent }]} onPress={() => setSettingsVisible(false)}>
              <Text style={styles.actionText}>Close</Text>
            </Pressable>
          </View>
        </View>
      </Modal>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  safe: { flex: 1 },
  header: {
    paddingHorizontal: 18,
    paddingTop: 8,
    paddingBottom: 14,
    borderBottomWidth: StyleSheet.hairlineWidth,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  headerTextWrap: { gap: 2 },
  appTitle: { fontSize: 28, fontWeight: '800', letterSpacing: 0.2 },
  appSubtitle: { fontSize: 13 },
  menuButton: {
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 18,
  },
  menuButtonText: { color: '#ffffff', fontWeight: '700' },
  scrollContent: {
    paddingHorizontal: 16,
    paddingTop: 16,
    paddingBottom: 24,
    gap: 14,
  },
  hero: {
    borderRadius: 24,
    borderWidth: StyleSheet.hairlineWidth,
    padding: 16,
  },
  heroRow: { flexDirection: 'row', justifyContent: 'space-between' },
  heroLabel: { fontSize: 12, marginBottom: 4 },
  heroValue: { fontSize: 18, fontWeight: '700' },
  editorCard: {
    borderRadius: 28,
    borderWidth: StyleSheet.hairlineWidth,
    padding: 16,
  },
  sectionHeader: { marginBottom: 12 },
  sectionTitle: { fontSize: 17, fontWeight: '700' },
  sectionHint: { fontSize: 12, marginTop: 2 },
  editor: {
    borderRadius: 22,
    borderWidth: StyleSheet.hairlineWidth,
    minHeight: 260,
    paddingHorizontal: 18,
    paddingTop: 16,
    paddingBottom: 16,
    textAlignVertical: 'top',
  },
  chipsWrap: { marginTop: 14 },
  chipsScroll: { gap: 10, paddingRight: 8 },
  chip: {
    paddingHorizontal: 14,
    paddingVertical: 10,
    borderRadius: 999,
    borderWidth: StyleSheet.hairlineWidth,
  },
  chipText: { fontWeight: '600' },
  actionsRow: {
    flexDirection: 'row',
    gap: 10,
    paddingHorizontal: 2,
  },
  actionButton: {
    flex: 1,
    borderRadius: 18,
    paddingVertical: 16,
    alignItems: 'center',
    justifyContent: 'center',
  },
  actionText: { color: '#ffffff', fontWeight: '800' },
  definitionCard: {
    borderRadius: 24,
    borderWidth: StyleSheet.hairlineWidth,
    padding: 16,
  },
  definitionText: {
    marginTop: 10,
    fontSize: 14,
    lineHeight: 20,
  },
  modalBackdrop: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.45)',
    justifyContent: 'flex-end',
  },
  modalSheet: {
    borderTopLeftRadius: 28,
    borderTopRightRadius: 28,
    borderWidth: StyleSheet.hairlineWidth,
    padding: 20,
    paddingBottom: 28,
  },
  sheetHandle: {
    width: 54,
    height: 5,
    borderRadius: 999,
    backgroundColor: 'rgba(255,255,255,0.25)',
    alignSelf: 'center',
    marginBottom: 14,
  },
  modalTitle: { fontSize: 22, fontWeight: '800' },
  modalCaption: { fontSize: 13, marginTop: 4, marginBottom: 18 },
  optionLabel: { fontSize: 14, fontWeight: '700', marginTop: 10, marginBottom: 10 },
  themeRow: { flexDirection: 'row', flexWrap: 'wrap', gap: 10 },
  themePill: {
    paddingHorizontal: 14,
    paddingVertical: 10,
    borderRadius: 999,
    borderWidth: StyleSheet.hairlineWidth,
  },
  sliderRow: { flexDirection: 'row', gap: 10 },
  sliderButton: {
    flex: 1,
    paddingVertical: 12,
    alignItems: 'center',
    borderRadius: 16,
    borderWidth: StyleSheet.hairlineWidth,
  },
  closeButton: {
    marginTop: 20,
    paddingVertical: 16,
    borderRadius: 18,
    alignItems: 'center',
  },
});
