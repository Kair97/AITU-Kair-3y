# Simpler, shorter answers for ISF Assignment 2 (v2). Order = order of "Type your answers here" in the docx.

ANSWERS = [
    # 0 man sections
    "NAME, SYNOPSIS, DESCRIPTION, OPTIONS, EXAMPLES, FILES, AUTHOR, SEE ALSO.",
    # 1 cp
    "cp copies files or folders from one place to another. The original file stays where it was.",
    # 2 pwd
    "man pwd. pwd means \"print working directory\", it shows the full path of the folder I am in right now.",
    # 3
    "/home/analyst",
    # 4
    "/home/analyst/cyops_folder3",
    # 5
    "cd ~ brought me back to /home/analyst. The ~ sign is a short way to write the home folder of the user, "
    "so cd ~ always goes home from anywhere.",
    # 6
    "Nothing changes, I am still in cyops_folder3, because . means the current folder.",
    # 7
    "I go one level up, to the parent folder /home/analyst.",
    # 8
    "/home",
    # 9
    "/",
    # 10
    "Still /. The root folder is the top, there is nothing above it.",
    # 11
    "Yes. The > sends the output of echo into the file instead of the screen, so nothing is printed. "
    "The file is created automatically.",
    # 12
    "The old text was replaced. > overwrites the whole file, so only the DIFFERENT message is left.",
    # 13
    "This time the new line was added at the end. >> appends to the file and keeps the old text, so now there are two lines.",
    # 14
    "4: cyops_folder1, cyops_folder2, cyops_folder3 and some_text_file.txt. "
    "(I did this lab in an Ubuntu container, so the folders Desktop, Downloads etc. from the Cisco VM are not there.)",
    # 15
    "5 more. ls -la also shows the hidden entries: . and .., and the files .bash_logout, .bashrc and .profile. "
    "Names that start with a dot are hidden unless you use -a.",
    # 16
    "Yes, a folder with a dot at the start is hidden too. In my output the only hidden directories are . and ..",
    # 17
    ".bashrc, .profile, .bash_logout",
    # 18
    "Source: /home/analyst/some_text_file.txt\nDestination: /home/analyst/cyops_folder2/",
    # 19
    "mv cyops_folder2/some_text_file.txt .",
    # 20
    "It is faster once you know the commands, and you can do things in one line that take many clicks in a GUI. "
    "It works on servers with no desktop and over SSH. You can combine commands, save them in scripts and repeat them, "
    "and it uses almost no resources. For security work most tools and logs are used from the terminal anyway.",
    # 21 Lab 2.2 Part 1 Step 1
    "- Employees took free USB drives from the trade fair and plugged them into work computers.\n"
    "- Nothing stopped the malware from running (no USB control, antivirus did not catch it).\n"
    "- The network was not segmented, so the malware could spread and scan other machines.\n"
    "- The content management software was old and not patched, so it could be exploited.\n"
    "- Nobody was watching outgoing traffic, so data was taken out through DNS tunnelling for months without anyone noticing.",
    # 22 Part 1 Step 2
    "USB drives: train staff not to plug in unknown USB sticks, block or allow-list USB storage with Group Policy, "
    "turn off autorun, block programs that run from USB (CISA CM0115).\n"
    "Malware on PCs: good antivirus/EDR on all computers, users without admin rights.\n"
    "Spreading in the network: split the network into segments, put the content servers in their own VLAN behind a firewall, "
    "use IDS to notice scanning.\n"
    "Old software: keep a list of all software, scan for vulnerabilities and install updates on time.\n"
    "DNS tunnelling: let computers use only the company DNS servers, block other outgoing DNS, "
    "monitor DNS for strange long queries and too much traffic.\n"
    "Data theft: encrypt the video files, limit who can access them, keep backups and have an incident response plan.",
    # 23 Part 2 Step 1
    "1. Attackers broke into the equipment supplier, which had weak security.\n"
    "2. They used the supplier's connection to the woodworking machine to get into the company network.\n"
    "3. They found the server that takes online payments.\n"
    "4. They logged in with a user account that had a weak password and got into the customer database.\n"
    "5. Customer and card data was stored in an easy-to-read file.\n"
    "6. They uploaded the file to a hacker server and sold the data.",
    # 24 Part 2 Step 2
    "Supplier: check the supplier's security and put security rules in the contract.\n"
    "Supplier connection: put the woodworking machine in a separate network that cannot reach the payment server, "
    "and use a VPN with MFA that is turned on only when the supplier needs it.\n"
    "Getting to the payment server: network segmentation and firewall rules, keep card data separate (PCI DSS).\n"
    "Weak password: strong password policy, MFA, lock accounts after failed logins, remove unused accounts.\n"
    "Readable file: do not keep card numbers at all (use a payment provider), encrypt the customer database.\n"
    "Data upload: monitor outgoing traffic and alert on large uploads.",
    # 25 Reflection 1
    "CISA countermeasure CM0115 about blocking programs from USB "
    "(https://www.cisa.gov/eviction-strategies-tool/info-countermeasures/CM0115), "
    "NIST SP 1334 about USB/portable media risks, the CISA joint advisory AA20-245A which mentions checking DNS traffic "
    "for data exfiltration (https://www.cyber.gc.ca/en/guidance/joint-cybersecurity-advisory), "
    "the CISA guide on securing remote access software, and PCI DSS for card data.",
    # 26
    "https://eset.com/blog/en/business-topics/prevention-and-awareness/eset-smb-cyber-readiness-index-2026/",
    # 27
    "ESET (SMB Cyber Readiness Index 2026, June 2026)",
    # 28
    "ESET is a cybersecurity company that sells antivirus and business security products. "
    "Since it is a vendor, the report also advertises their products, but it is based on a survey of 4,400 businesses.",
]

THREATS = [
    ("Phishing / social engineering",
     "Train employees, filter emails, use MFA so a stolen password is not enough."),
    ("Weak or stolen passwords",
     "MFA, password manager, strong password policy, remove old accounts."),
    ("Unpatched software",
     "Turn on automatic updates, scan for vulnerabilities, replace software that is no longer supported."),
    ("Malware and ransomware",
     "Antivirus/EDR on every device, offline backups, users without admin rights."),
    ("Supply chain / third-party attacks",
     "Check suppliers' security, give them limited access with MFA, keep their systems in a separate network."),
]

JOE_NOTE = ("Ubuntu already created /home/joe as 750. I changed it to 755 so analyst could open it, then to 700 so "
            "analyst got \"Permission denied\", and set examplefile to 764 (-rwxrw-r--). At the end I set the folder "
            "back to 750: joe has full access, his group can read and enter, others have nothing.")

TERM_NOTE = ("Terminal output (I ran the lab in an Ubuntu 22.04 Docker container as user analyst, "
             "man is not installed there, so I used --help):")
