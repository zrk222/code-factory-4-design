#!/usr/bin/env python3
"""
Prestige Design Auto-Fixer & Formatter
Automatically patches common UI violations in HTML, JSX, and TSX files:
- Injects focus ring modifiers and tactile active states for Tailwind/CSS
- Adds disabled state feedback to interactive elements
- Patches 4-state interactive attributes (aria-busy, loading indicators)
- Injects 1-tap recovery buttons into dead-end error containers
"""

import sys
import re
import argparse
from pathlib import Path
from bs4 import BeautifulSoup

class PrestigeAutoFixer:
    def __init__(self, content: str, filepath: Path, is_jsx: bool = False):
        self.content = content
        self.filepath = filepath
        self.is_jsx = is_jsx
        self.fixes_applied = 0
        self.log = []

    def fix_tailwind_interactive(self):
        """Patch Tailwind focus rings, active scale, and disabled states"""
        # Match class or className attributes on button / input / a tags
        pattern = r'<(button|a|input)\b([^>]*?)\b(class|className)=(["\'])(.*?)\4([^>]*?)>'
        
        def replacer(match):
            tag = match.group(1)
            pre_attrs = match.group(2)
            attr_name = match.group(3)
            quote = match.group(4)
            classes = match.group(5)
            post_attrs = match.group(6)
            
            modified_classes = classes
            fixed_items = []
            
            # Check focus ring
            if 'focus:' not in classes and 'focus-visible:' not in classes:
                modified_classes += ' focus:outline-none focus:ring-2 focus:ring-indigo-500'
                fixed_items.append('focus-ring')
                
            # Check tactile active state
            if 'active:' not in classes and tag == 'button':
                modified_classes += ' active:scale-95 transition-transform'
                fixed_items.append('tactile-active')
                
            # Check disabled visual feedback
            if 'disabled:' not in classes and tag in ['button', 'input']:
                modified_classes += ' disabled:opacity-50 disabled:cursor-not-allowed'
                fixed_items.append('disabled-state')
                
            if fixed_items:
                self.fixes_applied += len(fixed_items)
                self.log.append(f"Patched <{tag}> classes: added {', '.join(fixed_items)}")
                return f'<{tag}{pre_attrs}{attr_name}={quote}{modified_classes.strip()}{quote}{post_attrs}>'
            
            return match.group(0)

        self.content = re.sub(pattern, replacer, self.content, flags=re.IGNORECASE)

    def fix_system_states(self):
        """Inject aria-busy and state attributes to interactive elements lacking loading indicators"""
        pattern = r'<(button)\b([^>]*?)>'
        
        def replacer(match):
            attrs = match.group(2)
            if 'aria-busy' not in attrs and 'isLoading' not in attrs and 'isPending' not in attrs:
                self.fixes_applied += 1
                self.log.append("Injected default `aria-busy=\"false\"` for 4-state completeness")
                return f'<button aria-busy="false"{attrs}>'
            return match.group(0)

        self.content = re.sub(pattern, replacer, self.content, flags=re.IGNORECASE)

    def fix_service_recovery(self):
        """Auto-inject 1-tap recovery buttons into dead-end error containers"""
        soup = BeautifulSoup(self.content, 'html.parser')
        error_containers = soup.find_all(class_=re.compile(r'error|alert|failure', re.I)) + \
                          soup.find_all(attrs={"role": "alert"})
        
        modified = False
        for err in error_containers:
            recovery_btns = err.find_all(['button', 'a'])
            if not recovery_btns:
                # Create a 1-tap retry button
                new_btn = soup.new_tag('button')
                new_btn['data-action'] = 'retry'
                new_btn['class'] = 'mt-2 px-3 py-1 bg-red-600 text-white text-xs font-semibold rounded hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500 active:scale-95 transition-transform'
                new_btn.string = '1-Tap Re-sync Connection'
                err.append(new_btn)
                modified = True
                self.fixes_applied += 1
                self.log.append("Auto-injected 1-tap recovery button into dead-end error container")
        
        if modified:
            self.content = str(soup)

    def run(self) -> str:
        self.fix_tailwind_interactive()
        self.fix_system_states()
        self.fix_service_recovery()
        return self.content

def main():
    parser = argparse.ArgumentParser(description="Prestige Design Auto-Fixer & Formatter")
    parser.add_argument("file", help="Path to HTML/JSX/TSX file to fix")
    parser.add_argument("--write", "-w", action="store_true", help="Overwrite file in place")
    args = parser.parse_args()

    filepath = Path(args.file)
    if not filepath.exists():
        print(f"Error: File '{filepath}' not found.")
        sys.exit(1)

    content = filepath.read_text(encoding='utf-8')
    is_jsx = filepath.suffix.lower() in ['.jsx', '.tsx']
    
    fixer = PrestigeAutoFixer(content, filepath, is_jsx)
    fixed_content = fixer.run()

    print(f"\n==========================================")
    print(f" PRESTIGE DESIGN AUTO-FIXER REPORT ")
    print(f" Target: {filepath.name}")
    print(f" Total Fixes Applied: {fixer.fixes_applied}")
    print(f"==========================================\n")

    for idx, log_entry in enumerate(fixer.log, 1):
        print(f" {idx}. [AUTO-FIX] {log_entry}")

    if args.write and fixer.fixes_applied > 0:
        filepath.write_text(fixed_content, encoding='utf-8')
        print(f"\n✅ File successfully updated in place: {filepath}")
    elif not args.write and fixer.fixes_applied > 0:
        print(f"\nℹ️ Dry-run completed. Pass `-w` or `--write` to overwrite the file.")

if __name__ == "__main__":
    main()
