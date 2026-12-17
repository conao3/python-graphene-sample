.DELETE_ON_ERROR:

.PHONY: all
all: dvdrental.tar

dvdrental.zip:
	curl --fail --silent --show-error --location --retry 3 https://www.postgresqltutorial.com/wp-content/uploads/2019/05/dvdrental.zip -o "$@"

dvdrental.tar: dvdrental.zip
	unzip -p "$<" dvdrental.tar > "$@"
	test -s "$@"
