srpm:
	dnf -y install rpmdevtools
	spectool -g -R openchamber.spec
	rpmbuild -bs --define "_sourcedir $(shell pwd)" --define "_srcrpmdir $(outdir)" openchamber.spec
