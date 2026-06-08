.PHONY: deps check-deps tex pdf chapter clean distclean watch print-ready

deps:
	bookbuild deps

check-deps:
	bookbuild check-deps

tex:
	bookbuild tex

pdf:
	bookbuild pdf

chapter:
	@test -n "$(CH)" || (echo "usage: make chapter CH=chapter-slug" && exit 2)
	bookbuild chapter "$(CH)"

clean:
	bookbuild clean

distclean:
	bookbuild distclean

watch:
	bookbuild watch

print-ready:
	bookbuild print-ready

