from key_manager.core.browser_reader import BrowserPasswordReader

r = BrowserPasswordReader()
passwords = r.read_passwords('chrome-profiles')
print(f"Total: {len(passwords)} passwords")

# 检查密码
empty_count = 0
failed_count = 0
valid_count = 0

for p in passwords:
    pwd = p.get('password', '')
    if pwd == '[解密失败]':
        failed_count += 1
    elif not pwd:
        empty_count += 1
    else:
        valid_count += 1

print(f"Valid: {valid_count}, Empty: {empty_count}, Failed: {failed_count}")

if passwords:
    print("\nFirst 1 sample (password hidden):")
    p = passwords[0]
    print(f"URL: {p['url'][:50]}...")
    print(f"Username: {p['username']}")
    print(f"Password: {'*' * 8}")
