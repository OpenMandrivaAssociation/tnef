Summary:	Decodes MS-TNEF attachments
Name:		tnef
Version:	1.5.0
Release:	2
License:	GPL
Group:		Networking/Mail
URL:		https://sourceforge.net/projects/tnef/
Source0:	https://github.com/verdammelt/tnef/archive/%{version}.tar.gz
BuildRequires:	automake
BuildRequires:	make
BuildRequires:	mawk
BuildRequires:	gettext-devel
BuildRequires:	autoconf2.5

%description
TNEF is a program for unpacking MIME attachments of type "application/ms-tnef".
This is a Microsoft only attachment. Due to the proliferation of Microsoft
Outlook and Exchange mail servers, more and more mail is encapsulated into
this format. The TNEF program allows one to unpack the attachments which were
encapsulated into the TNEF attachment. Thus alleviating the need to use
Microsoft Outlook to view the attachment.

%prep
%setup -q

%build
autoreconf -fiv
%configure
%make_build

# Parsing and writing attachments dominate. The test corpus covers
# listing, body extraction, and path checks.
%pgo
tnef=
for cand in ./src/tnef ./_OMV_rpm_build/src/tnef; do
	if [ -x "$cand" ]; then
		tnef=$cand
		break
	fi
done
if [ -z "$tnef" ]; then
	echo "PGO: instrumented tnef not found" >&2
	find . -name tnef -type f || true
	exit 1
fi
train=$(mktemp -d)
trap 'rm -rf "$train"' EXIT
for f in tests/files/datafiles/*.tnef; do
	"$tnef" -t "$f" >/dev/null
	"$tnef" --list-with-mime-types "$f" >/dev/null
	"$tnef" --overwrite --directory "$train" --save-body --body-pref=ALL "$f" >/dev/null || true
	"$tnef" --overwrite --use-paths --unix-paths --directory "$train" "$f" >/dev/null || true
done
for pref in r h t rh ALL; do
	"$tnef" --overwrite --directory "$train" --save-body --body-pref="$pref" \
		tests/files/datafiles/no-body.tnef >/dev/null
	"$tnef" --overwrite --directory "$train" --save-body --body-pref="$pref" \
		tests/files/datafiles/one-file.tnef >/dev/null
done

%check
# The cmdline tests unpack into one directory. A parallel run collides.
make -j1 check

%install
%makeinstall_std

%files
%doc AUTHORS ChangeLog NEWS THANKS doc/FAQ
%{_bindir}/tnef
%{_mandir}/man1/tnef.1*
