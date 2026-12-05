"""Optimize filter lookup without changing the existing rule parser or rules."""
from pathlib import Path

p = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/AdBlocker.java")
s = p.read_text(encoding="utf-8")

def replace(old, new):
    global s
    if s.count(old) != 1:
        raise RuntimeError("Unexpected AdBlocker source: " + old[:100])
    s = s.replace(old, new, 1)

replace("""    private final Set<String> domains = Collections.synchronizedSet(new HashSet<String>());
    private final Set<String> paths = Collections.synchronizedSet(new HashSet<String>());
    private final Set<String> exceptions = Collections.synchronizedSet(new HashSet<String>());""", """    // Only the constructor and the single rule-update executor mutate these sets.
    private final Set<String> domains = new HashSet<>();
    private final Set<String> paths = new HashSet<>();
    private final Set<String> exceptions = new HashSet<>();
    private static final class RuleSnapshot {
        final Set<String> domains;
        final Set<String> exceptions;
        final String[] paths;
        RuleSnapshot(Set<String> domains, Set<String> exceptions, Set<String> paths) {
            this.domains = Collections.unmodifiableSet(new HashSet<>(domains));
            this.exceptions = Collections.unmodifiableSet(new HashSet<>(exceptions));
            this.paths = paths.toArray(new String[0]);
        }
    }
    private volatile RuleSnapshot rules;

    private void publishRules() {
        rules = new RuleSnapshot(domains, exceptions, paths);
    }

    private static boolean matchesHost(Set<String> rules, String host) {
        if (rules.contains(host)) return true;
        for (int i = host.indexOf('.'); i >= 0; i = host.indexOf('.', i + 1)) {
            if (rules.contains(host.substring(i + 1))) return true;
        }
        return false;
    }""")
replace("""        for (String d : BUILTIN_DOMAINS) if (!d.contains(" ")) domains.add(d);
        // Parse""", """        for (String d : BUILTIN_DOMAINS) if (!d.contains(" ")) domains.add(d);
        publishRules();
        // Parse""")
replace("""        synchronized (exceptions) {
            for (String allowed : exceptions) if (host.equals(allowed) || host.endsWith("." + allowed)) return false;
        }
        synchronized (domains) {
            for (String domain : domains) if (host.equals(domain) || host.endsWith("." + domain)) return true;
        }""", """        RuleSnapshot snapshot = rules;
        if (matchesHost(snapshot.exceptions, host)) return false;
        if (matchesHost(snapshot.domains, host)) return true;""")
replace("""        synchronized (paths) {
            for (String rulePath : paths) if (full.contains(rulePath)) return true;
        }""", """        for (String rulePath : snapshot.paths) if (full.contains(rulePath)) return true;""")
replace("""        } catch (Exception ignored) { }
    }

    private static String normalizeHost""", """        } catch (Exception ignored) { }
        publishRules();
    }

    private static String normalizeHost""")
p.write_text(s, encoding="utf-8")
print("AdBlocker: lock-free rule snapshots and domain suffix lookup")
